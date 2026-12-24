#!/usr/bin/env python3
"""Pixels from megapixels + aspect ratio — the arithmetic only.

Parsing word-y requests into these parameters is the caller's job (that
part is cheap for a language model); computing w/h from an area and a ratio
is the part that goes wrong in prose. Exactly one of --mp / --width /
--height / --p, plus the ratio:

  resolve_size.py --mp 4 --wr 3 --hr 4            -> already-swapped ratios
  resolve_size.py --mp 4 --wr 4 --hr 3 --orientation portrait
  resolve_size.py --width 2048 --wr 3 --hr 2
  resolve_size.py --p 1080 --wr 16 --hr 9        (the "1080p" form: short
    side + ratio; landscape unless --orientation portrait)

Sides are rounded to 16 (always engine-legal; the engine's own rounding has
nothing left to do), and the result prints with its true aspect and achieved
megapixels. No guessing: contradictory or missing inputs exit 2.
"""
import argparse, json, math, sys

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--mp", type=float, help="target megapixels")
    src.add_argument("--width", type=int, help="fixed width in px")
    src.add_argument("--height", type=int, help="fixed height in px")
    src.add_argument("--p", dest="short", type=int,
                     help="short side in px — the '1080p' form (ratio still required)")
    ap.add_argument("--wr", type=float, required=True, help="width ratio part")
    ap.add_argument("--hr", type=float, required=True, help="height ratio part")
    ap.add_argument("--orientation", choices=["portrait", "landscape"],
                    help="final canvas direction; swaps the canvas, never the ratio")
    cli = ap.parse_args()
    if cli.wr <= 0 or cli.hr <= 0:
        sys.exit("wr and hr must be positive")
    m = 16

    if cli.mp is not None:
        k = math.sqrt(cli.mp * 1e6 / (cli.wr * cli.hr))
    elif cli.width is not None:
        k = cli.width / cli.wr
    elif cli.short is not None:
        k = cli.short / min(cli.wr, cli.hr)
    else:
        k = cli.height / cli.hr
    rnd = lambda x: max(m, round(x / m) * m)
    w, h = rnd(cli.wr * k), rnd(cli.hr * k)
    if cli.orientation == "portrait" and w > h:
        w, h = h, w
    if cli.orientation == "landscape" and h > w:
        w, h = h, w
    g = math.gcd(w, h)
    print(json.dumps({"width": w, "height": h, "size": f"{w}x{h}",
                      "aspect": f"{w // g}:{h // g}", "mp": round(w * h / 1e6, 2)}))

if __name__ == "__main__":
    main()
