"""Run the bundled Blender checks from a normal Python interpreter (3.10+)."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def blender_path(explicit):
    binary = explicit or os.environ.get("BLENDER_BIN")
    if binary:
        return shutil.which(binary)
    found = shutil.which("blender")
    if found:
        return found
    if sys.platform == "win32":
        return shutil.which(str(Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
                                / "Blender Foundation/Blender 5.2/blender.exe"))
    if sys.platform == "darwin":
        return shutil.which("/Applications/Blender.app/Contents/MacOS/Blender")


def run(binary, report, options, scene=None):
    cmd = [binary, "--background", "--factory-startup", "--disable-autoexec"]
    if scene:
        cmd.append(str(scene))
    script = Path(__file__).resolve().with_name("asset_check.py")
    cmd.extend(["--python-exit-code", "7", "-P", str(script), "--", "--report", str(report)])
    result = subprocess.run([*cmd, *map(str, options)])
    if result.returncode:
        sys.exit(result.returncode)
    if not report.is_file() or json.loads(report.read_text(encoding="utf-8")).get("passed") is not True:
        sys.exit(f"Missing or failed report: {report}")
    print(f"PASS {report}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Saved .blend or existing .glb/.fbx")
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--blender", help="Blender executable (default: BLENDER_BIN or auto-detect)")
    parser.add_argument("--contract", type=Path)
    parser.add_argument("--format", choices=["glb", "fbx"], help="Export and reimport. Omit to audit only.")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--collection")
    scope.add_argument("--all", action="store_true", help="Include the entire active scene")
    args = parser.parse_args()
    source = args.source.resolve()
    suffix = source.suffix.lower()
    if not source.is_file() or suffix not in {".blend", ".glb", ".fbx"}:
        parser.error("Choose a .blend, .glb or .fbx file")
    if suffix == ".blend":
        if not (args.collection or args.all):
            parser.error("Specify --collection NAME or --all for a .blend file")
    elif args.format or args.collection is not None or args.all:
        parser.error("Scope and export options only apply to .blend files")
    if args.contract and not args.contract.is_file():
        parser.error("Missing contract file")
    binary = blender_path(args.blender)
    if not binary:
        parser.error("Blender not found. Set --blender or BLENDER_BIN to its executable.")
    out = args.out.resolve()
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("Choose a new output directory")
    options = ["--contract", args.contract.resolve()] if args.contract else []
    if suffix != ".blend":
        run(binary, out / "check.json", [*options, "--reopen", source])
        return
    if args.collection:
        options.extend(["--collection", args.collection])
    if not args.format:
        run(binary, out / "check.json", options, source)
        return
    target = out / f"{source.stem}.{args.format}"
    baseline = out / "export.json"
    run(binary, baseline, [*options, "--export", target], source)
    if not target.is_file():
        sys.exit(f"Missing export: {target}")
    run(binary, out / "back.json", ["--reopen", target, "--baseline", baseline])


if __name__ == "__main__":
    main()
