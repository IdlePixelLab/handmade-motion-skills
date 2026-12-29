"""Copy one or more Handmade Motion skills into a project. No network or third-party imports."""

import argparse
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAMES = ("felt-stopmotion", "clay-theatre")
EXTENSIONS = {".md", ".py", ".yaml", ".html", ".css", ".js", ".json", ".jpg", ".png", ".mp4"}


def contents(name):
    """Return the distributable files. Skip editor caches and refuse links or unexpected files."""
    if name not in NAMES:
        raise ValueError(f"Unknown skill: {name}")
    source = SKILLS / name
    if SKILLS.is_symlink() or source.is_symlink():
        raise ValueError(f"Expected a real source directory: {source}")
    result = {}
    for path in sorted(source.rglob("*")):
        rel = path.relative_to(source)
        if path.is_symlink():
            raise ValueError(f"Unexpected link: {path}")
        if path.is_dir() or "__pycache__" in rel.parts or path.name in {".DS_Store", "Thumbs.db"}:
            continue
        if not path.is_file() or (path.name != "LICENSE" and path.suffix not in EXTENSIONS):
            raise ValueError(f"Unexpected file in {name}: {rel}")
        result[rel.as_posix()] = path
    for required in ("LICENSE", "SKILL.md", "agents/openai.yaml", "scripts/make.py"):
        if required not in result:
            raise ValueError(f"{name} is missing {required}")
    front = result["SKILL.md"].read_text(encoding="utf-8").split("---", 2)
    if len(front) != 3 or not re.search(rf"^name: {re.escape(name)}$", front[1], re.M):
        raise ValueError(f"Wrong skill name in {source}")
    return result


def install(project, names):
    project = project.expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError(f"Expected a project directory: {project}")
    target = project / ".agents" / "skills"
    selected = {name: contents(name) for name in names}
    for path in (target.parent, target):
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Expected an ordinary directory: {path}")
    for name in selected:
        dest = target / name
        if dest.exists() or dest.is_symlink():
            raise ValueError(
                f"Already exists: {dest}. Move your previous copy aside before installing."
            )
        if dest.is_relative_to(SKILLS):
            raise ValueError("Choose a project outside the source skills/ directory.")
    target.mkdir(parents=True, exist_ok=True)
    # Finish all copying before any skill is visible to Codex.
    with tempfile.TemporaryDirectory(prefix=".handmade-", dir=target.parent) as tmp:
        stage = Path(tmp)
        for name, files in selected.items():
            for rel, source in files.items():
                new = stage / name / rel
                new.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, new)
        for name in selected:
            destination = target / name
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
            (stage / name).rename(destination)
            print(f"Installed {destination}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("skills", nargs="*", metavar="SKILL", help="One or both of " + ", ".join(NAMES))
    ap.add_argument(
        "--project", type=Path, default=Path.cwd(), help="Existing project (default: current directory)"
    )
    args = ap.parse_args()
    try:
        install(args.project, args.skills or NAMES)
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
