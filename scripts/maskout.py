#!/usr/bin/env python3
"""Paint regions flat (default white) — the delete step of mask-and-regenerate repair.

Boxes are native pixels x,y,w,h, given by whoever LOOKED at the image (the
driver's own reading of it is the coordinate source; this tool only paints).
Feed the flattened image back through an edit with the ORIGINAL generation
request (ComfyUI/PNG sidecar: exiftool -GenerationData) so the model repaints
the holes in its own style.

  maskout.py IN.png --out OUT.png --box 150,1400,410,380 --box 620,600,180,210
"""
import argparse, sys
from PIL import Image

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("image")
ap.add_argument("--out", required=True)
ap.add_argument("--box", action="append", required=True, metavar="x,y,w,h")
ap.add_argument("--color", default="white")
ap.add_argument("--blur", type=int, default=0, help="feather edges (px): softer seams")
cli = ap.parse_args()

im = Image.open(cli.image).convert("RGB")
from PIL import ImageDraw, ImageFilter
if cli.blur:
    mask = Image.new("L", im.size, 0)
    for b in cli.box:
        x, y, w, h = map(int, b.split(","))
        ImageDraw.Draw(mask).rectangle((x, y, x + w, y + h), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(cli.blur))
    patch = Image.new("RGB", im.size, cli.color)
    im = Image.composite(patch, im, mask)
else:
    d = ImageDraw.Draw(im)
    for b in cli.box:
        x, y, w, h = map(int, b.split(","))
        d.rectangle((x, y, x + w, y + h), fill=cli.color)
im.save(cli.out)
print(f"WROTE {cli.out} ({len(cli.box)} regions painted {cli.color})")
