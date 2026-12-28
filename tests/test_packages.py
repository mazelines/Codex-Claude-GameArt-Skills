"""Check both releases as independent installations outside this checkout."""
from pathlib import Path
import re
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import package_skills as dist


class Packages(unittest.TestCase):
    def test_standalone_install(self):
        for target, parent in (("codex", ".agents"), ("claude", ".claude")):
            with self.subTest(target=target), tempfile.TemporaryDirectory(prefix="스킬 QA ") as tmp:
                directory = Path(tmp).resolve() / parent / "skills"
                archive = dist.archive(target)
                files = dist.contents(target)
                dist.verify(files, archive)
                with ZipFile(archive) as package:
                    package.extractall(directory)
                skill = directory / dist.NAME
                self.assertEqual(list(directory.iterdir()), [skill])
                self.assertTrue((skill / "SKILL.md").read_text(encoding="utf-8").startswith(
                    f"---\nname: {dist.NAME}\n"))
                self.assertEqual((skill / "agents/openai.yaml").exists(), target == "codex")
                self.assertEqual((skill / "scripts/roundtrip.py").exists(), target == "claude")
                for page in skill.rglob("*.md"):
                    for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                        if not link.startswith("https://"):
                            path = (page.parent / link).resolve()
                            self.assertTrue(path.is_relative_to(skill) and path.is_file(), link)
                for script in (skill / "scripts").glob("*.py"):
                    compile(script.read_bytes(), str(script), "exec")

    def test_archive_reproducibility_and_drift(self):
        for target in dist.TARGETS:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp:
                copy = Path(tmp) / "copy.zip"
                files = dist.contents(target)
                dist.build(files, copy)
                first = copy.read_bytes()
                dist.build(files, copy)
                self.assertEqual(first, copy.read_bytes())
                with self.assertRaises(ValueError):
                    dist.verify({**files, "SKILL.md": b"changed"}, copy)


if __name__ == "__main__":
    unittest.main()
