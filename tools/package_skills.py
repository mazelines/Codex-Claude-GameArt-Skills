"""Package one independent skill directory or verify existing archives (Python 3.10+)."""
import argparse
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "mazeline-game-art-3d"
TARGETS = ("codex", "claude")


def source(target):
    return ROOT / target / "skills" / NAME


def archive(target):
    return ROOT / "distributions" / target / f"{NAME}.zip"


def contents(target):
    root = source(target)
    allowed = {"SKILL.md"}
    if target == "codex":
        allowed.add("agents/openai.yaml")
    groups = {"scripts": {".py"}, "references": {".md"},
              "assets": {".json", ".svg", ".webp", ".png", ".jpg", ".jpeg"}}
    files = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if "__pycache__" in relative.parts:
            continue
        key = relative.as_posix()
        if path.is_symlink() or path.resolve() != root.resolve() / relative:
            raise ValueError(f"Unexpected link in {target}: {key}")
        if path.is_dir():
            continue
        if (key not in allowed and path.suffix not in groups.get(relative.parts[0], set())) or any(
                part.startswith(".") for part in relative.parts):
            raise ValueError(f"Review unexpected file in {target}: {key}")
        files[key] = path.read_bytes()
    if not allowed.issubset(files):
        raise ValueError(f"Missing {target} files: {allowed - files.keys()}")
    return dict(sorted(files.items()))


def build(files, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        pending = Path(tmp) / destination.name
        with ZipFile(pending, "w") as package:
            for path, data in files.items():
                entry = ZipInfo(f"{NAME}/{path}")  # fixed timestamp
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        pending.replace(destination)


def verify(files, destination):
    with ZipFile(destination) as package:
        expected = {f"{NAME}/{path}": data for path, data in files.items()}
        if package.namelist() != list(expected) or any(
                package.read(path) != data for path, data in expected.items()):
            raise ValueError(f"Archive differs from source: {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", choices=TARGETS, help="Default: both")
    parser.add_argument("--check", action="store_true", help="Check without rebuilding")
    args = parser.parse_args()
    for target in (args.target,) if args.target else TARGETS:
        files = contents(target)
        destination = archive(target)
        if not args.check:
            build(files, destination)
        verify(files, destination)
        print(f"Verified {len(files)} files in {destination}")


if __name__ == "__main__":
    main()
