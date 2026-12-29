"""Offline smoke tests for both source and project installs. Only standard Python is required."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

sys.dont_write_bytecode = True
from install import NAMES, ROOT, SKILLS, contents  # noqa: E402

SCRIPTS = ROOT / "scripts"
DOCS = ROOT / "docs"


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="motion test ")
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()

    def command(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-B", *map(str, args)],
            cwd=self.work,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=40,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr or result.stdout)
        return result.stdout

    def test_metadata_and_sources(self):
        self.assertEqual({p.parent.name for p in SKILLS.glob("*/SKILL.md")}, set(NAMES))
        for name in NAMES:
            files = contents(name)
            self.assertEqual(files["LICENSE"].read_bytes(), (ROOT / "LICENSE").read_bytes())
            front = files["SKILL.md"].read_text(encoding="utf-8").split("---", 2)[1]
            self.assertIn("license: MIT", front)
            self.assertIn("description:", front)
            self.assertIn("$" + name, files["agents/openai.yaml"].read_text(encoding="utf-8"))
            for source in files.values():
                if source.suffix == ".json":
                    json.loads(source.read_text(encoding="utf-8"))
                if source.suffix == ".py":
                    compile(source.read_bytes(), str(source), "exec")
                if source.suffix == ".html":
                    self.assertIn(files["LICENSE"].read_bytes().strip(), source.read_bytes())

    def test_docs_and_local_media(self):
        docs = [*ROOT.glob("*.md"), *SKILLS.rglob("*.md")]
        for file in docs:
            scope = SKILLS / file.relative_to(SKILLS).parts[0] if file.is_relative_to(SKILLS) else ROOT
            text = file.read_text(encoding="utf-8")
            links = re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", text)
            links += re.findall(r'\b(?:src|srcset)="([^"]+)"', text)
            for link in links:
                url = urlsplit(link)
                if url.scheme or not url.path:
                    continue
                path = (file.parent / unquote(url.path)).resolve()
                self.assertTrue(path.is_relative_to(scope) and path.exists(), f"{file} -> {link}")
        self.assertIn(b"ANIM", (DOCS / "stage.webp").read_bytes()[:90])

    def test_install_one_and_build_plans(self):
        for name in NAMES:
            project = self.work / name
            project.mkdir()
            self.command(SCRIPTS / "install.py", name, "--project", project)
            folder = project / ".agents" / "skills"
            self.assertEqual([p.name for p in folder.iterdir()], [name])
            installed = folder / name
            for rel, source in contents(name).items():
                self.assertEqual((installed / rel).read_bytes(), source.read_bytes(), rel)
            script = installed / "scripts" / "make.py"
            extra = ["--example", "paris"] if name == "clay-theatre" else []
            target = self.work / "unwritten"
            plan = self.command(script, target, "--study", "--dry-run", *extra)
            self.assertIn("--save", plan)
            self.assertNotIn("encode.py", plan)
            plan = self.command(script, target, "--movie", "--final", "--dry-run", *extra)
            for flag in (
                "--factory-startup",
                "--disable-autoexec",
                "encode.py",
                "check_stage.py",
                ".html",
            ):
                self.assertIn(flag, plan)
            self.command(script, target, "--study", "--movie", "--dry-run", success=False)
            self.assertFalse(target.exists())
            if extra:
                self.assertIn("berry.py", self.command(script, target, "--dry-run"))

    def test_joint_install_and_conflicts(self):
        self.command(SCRIPTS / "install.py")
        root = self.work / ".agents" / "skills"
        self.assertEqual({p.name for p in root.iterdir()}, set(NAMES))
        marker = root / NAMES[0] / "SKILL.md"
        marker.write_bytes(b"local edits")
        self.command(SCRIPTS / "install.py", success=False)
        self.assertEqual(marker.read_bytes(), b"local edits")
        fresh = self.work / "fresh"
        fresh.mkdir()
        self.command(SCRIPTS / "install.py", "--project", fresh, "../other", success=False)
        self.assertEqual(list(fresh.iterdir()), [])
        self.command(SCRIPTS / "install.py", NAMES[1], "--project", fresh)
        self.command(SCRIPTS / "install.py", "--project", fresh, success=False)
        self.assertFalse((fresh / ".agents" / "skills" / NAMES[0]).exists())

    def test_release_archives(self):
        folder = self.work / "archives"
        self.command(SCRIPTS / "package.py", folder)
        self.command(SCRIPTS / "package.py", folder, success=False)
        lines = (folder / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
        self.assertEqual(len(lines), len(NAMES))
        for line, name in zip(lines, NAMES):
            digest, filename = line.split("  ")
            file = folder / filename
            self.assertEqual(digest, sha256(file.read_bytes()).hexdigest())
            expected = {f"{name}/{rel}": p for rel, p in contents(name).items()}
            with ZipFile(file) as archive:
                self.assertCountEqual(archive.namelist(), expected.keys())
                for key, path in expected.items():
                    self.assertEqual(archive.read(key), path.read_bytes())

    def test_study_players(self):
        with ZipFile(DOCS / "handmade-motion-demos.zip") as archive:
            base = "handmade-motion-studies/"
            pages = ["felt-rabbit.html", "clay-berry.html"]
            self.assertCountEqual(
                archive.namelist(), [base + n for n in ["LICENSE", "START.html", *pages]]
            )
            index = archive.read(base + "START.html").decode("utf-8")
            for name in pages:
                self.assertIn(f'href="{name}"', index)
                page = archive.read(base + name).decode("utf-8")
                self.assertNotIn("@@", page)
                self.assertIn("MIT License", page)
                self.assertNotRegex(page, r'(?i)(?:src|href)\s*=\s*["\x27](?:https?:|file:|//)')
                self.assertIn("UklGR", page)
            cfg = json.loads(
                re.search(r"const cfg=([^\n]+);", archive.read(base + pages[0]).decode())[1]
            )
            self.assertEqual(
                cfg["impacts"],
                json.loads(
                    (SKILLS / "felt-stopmotion/assets/workshop/first_breath.json").read_text(
                        encoding="utf-8"
                    )
                )["impacts"],
            )
            self.assertEqual(
                archive.read(base + pages[1]),
                (SKILLS / "clay-theatre/references/gallery/berry.html").read_bytes(),
            )

    def test_timing(self):
        clay = SKILLS / "clay-theatre/assets/web"
        for key, count in (("paris", 264), ("berry", 36), ("saucer", 30)):
            book = json.loads((clay / f"{key}.json").read_text(encoding="utf-8"))
            previous = 0
            for stage in book["stages"]:
                self.assertTrue(previous < stage["hit"] <= stage["end"] < count)
                previous = stage["end"]
            self.assertEqual(previous, count - 1)
        book = json.loads(
            (SKILLS / "felt-stopmotion/assets/workshop/six.json").read_text(encoding="utf-8")
        )
        self.assertEqual(book["rest"][-1], 215)
        self.assertEqual(len(book["impacts"]), 6)
        for left, hit, right in zip(book["rest"], book["impacts"], book["rest"][1:]):
            self.assertLess(left, hit)
            self.assertLess(hit, right)


if __name__ == "__main__":
    unittest.main(verbosity=2)
