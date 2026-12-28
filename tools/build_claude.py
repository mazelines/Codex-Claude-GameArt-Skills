"""Build the Claude skill from shared game-art sources using Python 3.10+."""
import argparse
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "mazeline-game-art-3d"
SOURCE = ROOT / "skills" / NAME
CLAUDE = ROOT / "integrations" / "claude"
ARCHIVE = ROOT / "distributions" / "claude" / f"{NAME}.zip"
# Only ship reviewed files. Keep host-specific metadata and local output out.
SHARED = {
    "assets": ("character.example.json", "prop.example.json"),
    "references": ("commands.md", "deformation.md", "engines.md", "forms.md",
                   "lookdev.md", "review.md", "tool-routing.md", "topology.md"),
    "scripts": ("asset_check.py", "contract.py", "derive.py", "inspect_mesh.py",
                "silhouette.py", "views.py"),
}


def read(path):
    return path.read_text(encoding="utf-8").rstrip() + "\n"


def insert_after_heading(text, extra):
    lines = text.splitlines(keepends=True)
    i = next(i for i, line in enumerate(lines) if line.startswith("# "))
    lines.insert(i + 1, "\n" + read(CLAUDE / extra))
    return "".join(lines)


def contents():
    files = {f"{folder}/{name}": read(SOURCE / folder / name)
             for folder, names in SHARED.items() for name in names}
    files["SKILL.md"] = insert_after_heading(read(SOURCE / "SKILL.md"), "usage.md")
    files["scripts/roundtrip.py"] = read(CLAUDE / "roundtrip.py")
    commands = insert_after_heading(files["references/commands.md"], "commands.md")
    original = "$S = (Resolve-Path 'skills/mazeline-game-art-3d').Path"
    if commands.count(original) != 1:
        raise ValueError("Review the changed Blender command examples before packaging")
    files["references/commands.md"] = commands.replace(
        original, f"$S = Join-Path $HOME '.claude/skills/{NAME}'"
    ).replace("저장소 루트에서의 PowerShell", "개인 스킬 설치 후의 PowerShell")
    return {path: text.encode("utf-8") for path, text in sorted(files.items())}


def build(files, archive):
    archive.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=archive.parent) as tmp:
        pending = Path(tmp) / archive.name
        with ZipFile(pending, "w") as package:
            for path, data in files.items():
                entry = ZipInfo(f"{NAME}/{path}")  # fixed timestamp
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        pending.replace(archive)


def verify(files, archive):
    with ZipFile(archive) as package:
        expected = {f"{NAME}/{path}": data for path, data in files.items()}
        if package.namelist() != list(expected) or any(
                package.read(path) != data for path, data in expected.items()):
            raise ValueError("Claude ZIP differs from source. Run python tools/build_claude.py")


def install(files, parent):
    target = parent / NAME
    if target.exists() or target.is_symlink():
        existing = {p.relative_to(target).as_posix(): p.read_bytes()
                    for p in target.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        if existing != files:
            raise FileExistsError(f"Move the existing skill to a backup outside skills first: {target}")
        return target
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staged = Path(tmp) / NAME
        for path, data in files.items():
            dest = staged / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        staged.rename(target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the existing ZIP without rebuilding")
    parser.add_argument("--install", action="store_true", help="Install to ~/.claude/skills, preserving edits")
    args = parser.parse_args()
    files = contents()
    if not args.check:
        build(files, ARCHIVE)
    verify(files, ARCHIVE)
    print(f"Verified {len(files)} files in {ARCHIVE}")
    if args.install:
        print("Installed:", install(files, Path.home() / ".claude" / "skills"))


if __name__ == "__main__":
    main()
