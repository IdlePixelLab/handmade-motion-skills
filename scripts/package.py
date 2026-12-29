"""Create reproducible standalone Skill archives in a new directory, using the standard library."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import sys
import zipfile

sys.dont_write_bytecode = True
from install import NAMES, contents  # noqa: E402


def package(folder):
    bundles = {}
    for name in NAMES:
        paths = contents(name)
        front = paths["SKILL.md"].read_text(encoding="utf-8").split("---", 2)[1]
        match = re.search(r'^  version: "(\d+\.\d+\.\d+)"$', front, re.M)
        if not match:
            raise ValueError(f"Missing version for {name}")
        bundles[f"{name}-{match[1]}.zip"] = (name, paths)
    folder.mkdir(parents=True, exist_ok=False)
    hashes = []
    for output, (name, paths) in bundles.items():
        file = folder / output
        with zipfile.ZipFile(file, "x") as archive:
            for rel, path in paths.items():
                entry = zipfile.ZipInfo(f"{name}/{rel}", date_time=(2026, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, path.read_bytes(), zipfile.ZIP_DEFLATED, compresslevel=6)
        hashes.append(f"{sha256(file.read_bytes()).hexdigest()}  {output}\n")
        print(file)
    (folder / "SHA256SUMS.txt").write_bytes("".join(hashes).encode("ascii"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="New output directory")
    try:
        package(parser.parse_args().directory)
    except (OSError, ValueError) as err:
        parser.error(str(err))
