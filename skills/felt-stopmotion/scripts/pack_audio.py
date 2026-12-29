"""Pack a matched WAV into a fresh copy of a felt-stopmotion Blender scene.
Invoke after loading a kit .blend, in a separate Blender background process.
"""

import argparse
from pathlib import Path
import sys
import wave

import bpy


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("audio", type=Path)
    a.add_argument("output", type=Path)
    a.add_argument("--open-frame", type=int, help="Initial Blender frame shown when opening this copy")
    opt = a.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    if not (bpy.app.background and bpy.data.filepath):
        a.error("Load the original project in Blender background mode first")
    if opt.output.suffix.lower() != ".blend" or opt.output.exists():
        a.error("Choose a new .blend filename")
    if opt.audio.suffix.lower() != ".wav" or not opt.audio.is_file():
        a.error("Choose a local WAV")
    s = bpy.context.scene
    if s.sequence_editor and len(s.sequence_editor.strips):
        a.error("Use a fresh scene with no existing strips")
    frames = s.frame_end - s.frame_start + 1
    if opt.open_frame is not None and not s.frame_start <= opt.open_frame <= s.frame_end:
        a.error("Opening frame must lie on the timeline")
    seconds = frames * s.render.fps_base / s.render.fps
    with wave.open(str(opt.audio), "rb") as wav:
        if abs(wav.getnframes() / wav.getframerate() - seconds) > 0.001:
            a.error(f"The audio should be {seconds:.3f} seconds long")
    vse = s.sequence_editor or s.sequence_editor_create()
    fx = vse.strips.new_sound(
        "Foley • " + opt.audio.stem, str(opt.audio.resolve()), channel=1, frame_start=s.frame_start
    )
    duration = fx.duration if hasattr(fx, "duration") else fx.frame_final_duration
    if duration != frames:
        a.error("The strip duration differs from the shot length")
    if hasattr(fx.sound, "pack"):
        fx.sound.pack()
    else:
        bpy.ops.file.pack_all()
    if not fx.sound.packed_file or fx.sound.packed_file.size != opt.audio.stat().st_size:
        raise RuntimeError("Sound did not pack correctly")
    fx.sound.filepath = "//" + opt.audio.name
    s.render.use_sequencer = False
    s.frame_set(opt.open_frame if opt.open_frame is not None else s.frame_start)
    bpy.context.preferences.filepaths.save_version = 0
    opt.output.parent.mkdir(exist_ok=True, parents=True)
    result = bpy.ops.wm.save_as_mainfile(
        filepath=str(opt.output.resolve()), compress=True, relative_remap=False
    )
    if "FINISHED" not in result:
        raise RuntimeError("Could not save the packed copy")
    print("Saved project with", frames, "frames and embedded sound", fx.sound.filepath)


if __name__ == "__main__":
    main()
