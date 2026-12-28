"""Compare two aligned alpha masks. No automatic cropping, alignment, or rescaling."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def mask(path, channel):
    with Image.open(path) as im:
        if channel == "alpha" and "A" not in im.getbands() and "transparency" not in im.info:
            raise ValueError("Need transparency or an explicit white-on-black mask with --luma")
        m = im.convert("L") if channel == "luma" else im.convert("RGBA").getchannel("A")
        m = m.point(lambda p: 255 if p >= 128 else 0)
        if not m.getbbox() or m.getextrema()[0] > 0:
            raise ValueError("Mask must contain foreground AND background")
        return m


def compare(reference, render):
    if reference.size != render.size:
        raise ValueError("Match image dimensions and the camera before comparison")
    both = ImageChops.darker(reference, render)
    union = ImageChops.lighter(reference, render)
    count = lambda m: m.histogram()[255]
    return dict(iou=count(both) / count(union), reference_box=reference.getbbox(), render_box=render.getbbox(),
                missing_pixels=count(reference) - count(both), excess_pixels=count(render) - count(both))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reference", type=Path)
    ap.add_argument("render", type=Path)
    ap.add_argument("--luma", action="store_true")
    ap.add_argument("--minimum", type=float)
    args = ap.parse_args()
    if args.minimum is not None and not 0 <= args.minimum <= 1:
        ap.error("--minimum must be between 0 and 1")
    ch = "luma" if args.luma else "alpha"
    metrics = compare(mask(args.reference, ch), mask(args.render, ch))
    print(json.dumps(metrics))
    if args.minimum is not None and metrics["iou"] < args.minimum:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
