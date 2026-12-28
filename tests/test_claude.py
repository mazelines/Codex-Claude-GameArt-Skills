"""Test the shipped skill. Set BLENDER_BIN for the end-to-end asset tests."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_claude as dist


class Distribution(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="스킬 QA ")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.files = dist.contents()
        dist.verify(self.files, dist.ARCHIVE)
        with ZipFile(dist.ARCHIVE) as package:
            package.extractall(self.root / "skills")
        self.skill = self.root / "skills" / dist.NAME

    def test_portability(self):
        shared = {p.relative_to(dist.SOURCE).as_posix() for p in dist.SOURCE.rglob("*")
                  if p.is_file() and p.suffix in {".md", ".py", ".json"}}
        self.assertEqual(set(self.files), shared | {"scripts/roundtrip.py"})
        for path in shared - {"SKILL.md", "references/commands.md"}:
            self.assertEqual(self.files[path], (dist.SOURCE / path).read_bytes(), path)
        for page in self.skill.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if not target.startswith("https://"):
                    resolved = (page.parent / target).resolve()
                    self.assertTrue(resolved.is_relative_to(self.skill) and resolved.is_file(), target)
        copy = self.root / "copy.zip"
        dist.build(self.files, copy)
        first = copy.read_bytes()
        dist.build(self.files, copy)
        self.assertEqual(first, copy.read_bytes())
        with self.assertRaises(ValueError):
            dist.verify({**self.files, "SKILL.md": b"changed"}, copy)

    def test_install_preserves_local_edits(self):
        parent = self.root / "personal"
        skill = dist.install(self.files, parent)
        self.assertEqual(dist.install(self.files, parent), skill)
        edited = skill / "SKILL.md"
        edited.write_text("my changes", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            dist.install(self.files, parent)
        self.assertEqual(edited.read_bytes(), b"my changes")

    @unittest.skipUnless(shutil.which("claude"), "Claude Code is optional")
    def test_cli_discovery(self):
        # The plugin validator enumerates provided skills only with a manifest.
        manifest = self.root / ".claude-plugin" / "plugin.json"
        manifest.parent.mkdir()
        manifest.write_text(json.dumps(dict(name="mazeline", author={"name": "MazeLine"},
                                             version="1.0.0", description="Local validation fixture")))
        result = subprocess.run(["claude", "plugin", "validate", "--strict", "--json", str(self.root)],
                                stdout=subprocess.PIPE, timeout=40)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("mazeline:" + dist.NAME, json.loads(result.stdout)["provides"]["skills"])

    @unittest.skipUnless(os.environ.get("BLENDER_BIN"), "Set BLENDER_BIN to run Blender")
    def test_blender_launcher(self):
        fixture = Path(__file__).with_name("build_fixture.py").resolve()
        subprocess.run([os.environ["BLENDER_BIN"], "-b", "--factory-startup", "--disable-autoexec",
                        "--python-exit-code", "7", "-P", str(fixture), "--", str(self.root)],
                       cwd=self.root, check=True, timeout=150, stdout=subprocess.DEVNULL)
        launcher = self.skill / "scripts/roundtrip.py"
        contract = {"required_meshes": ["Pod"], "morphs": {"Pod": ["Pulse"]},
                    "require_uv": True, "skins": ["Pod"], "triangles": 288}
        (self.root / "limits.json").write_text(json.dumps(contract), encoding="utf-8")

        def check(source, folder, *args, code=0):
            cmd = [sys.executable, str(launcher), source, "--out", folder, *args]
            proc = subprocess.run(cmd, cwd=self.root, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=180)
            self.assertEqual(proc.returncode, code, proc.stdout[-1800:])
            return self.root / folder

        base = ["--collection", "Export", "--contract", "limits.json"]
        original = (self.root / "rig.blend").read_bytes()
        check("rig.blend", "missing-scope", code=2)
        self.assertFalse((self.root / "missing-scope").exists())
        audit = check("rig.blend", "검사", *base)
        self.assertEqual([p.name for p in audit.iterdir()], ["check.json"])
        for ext in ("glb", "fbx"):
            folder = check("rig.blend", ext, *base, "--format", ext)
            before, after = [json.loads((folder / name).read_bytes())
                             for name in ("export.json", "back.json")]
            self.assertEqual(before["sha256"], after["sha256"])
            self.assertEqual(after["meshes"]["Pod"]["morphs"], ["Pulse"])
            self.assertEqual(after["triangles"], 288)
            check("rig.blend", ext, "--all", code=2)
            self.assertTrue((folder / "back.json").is_file())
        check("glb/rig.glb", "reopened")
        bad = check("broken.blend", "bad", *base, "--format", "glb", code=7)
        self.assertFalse(json.loads((bad / "export.json").read_bytes())["passed"])
        self.assertFalse((bad / "broken.glb").exists() or (bad / "back.json").exists())
        self.assertEqual(original, (self.root / "rig.blend").read_bytes())


if __name__ == "__main__":
    unittest.main()
