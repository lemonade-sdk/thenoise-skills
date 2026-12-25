#!/usr/bin/env python3
"""Extract control maps from images — canny, lineart, softedge, depth, pose.

No diffusion model required (works while any model is resident), so map
making is free; conditioning is the user's next step: a map is an image, and
the usual pairing is `make_image.py --image MAP --ref-method vision
--prompt "render this sketch as ..."` — the encoder reads the composition
instead of repainting pixels.

  controlmap.py --list
  controlmap.py IMAGE --type canny [--type depth --type pose] [--out DIR]
  controlmap.py IMAGE --type canny --opts '{"canny": {"low": 30, "high": 60}}'

Maps come back the size of their source image; per-type option names and
bounds are printed by --list (they mirror the live GET /controlmaps schema).
"""
import argparse, base64, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from client import Thenoise  # noqa: E402


def show_list(tn):
    d = tn.get("/controlmaps")
    print("types:", ", ".join(sorted(d.get("controlmaps", {}))))
    if d.get("missing"):
        print("missing checkpoints:", d["missing"])
    if d.get("detectors"):
        print("pose detectors:", ", ".join(d["detectors"]))
    for kind, opts in sorted((d.get("options") or {}).items()):
        fields = ", ".join(f"{o['name']}={o.get('default')}" for o in opts)
        print(f"  {kind}: {fields}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", nargs="?")
    ap.add_argument("--type", action="append", default=[], help="control-map type(s), repeatable")
    ap.add_argument("--model", help="implementation for the type (default per GET /controlmaps)")
    ap.add_argument("--opts", help='raw JSON of per-type options, e.g. {"canny": {"low": 30}}')
    ap.add_argument("--out", help="directory for the maps (default: beside the input)")
    ap.add_argument("--list", action="store_true", help="list live types, defaults and gaps")
    cli = ap.parse_args()
    tn = Thenoise()
    if cli.list:
        show_list(tn)
        return
    if not cli.image:
        sys.exit("need an IMAGE (or --list)")
    types = cli.type or ["canny"]
    src = base64.b64encode(open(cli.image, "rb").read()).decode()
    stem = os.path.splitext(cli.image)[0]
    for t in types:
        body = {"image_b64": src, "type": t}
        if cli.model: body["model"] = cli.model
        if cli.opts:
            body.update(json.loads(cli.opts))
        dest = os.path.join(cli.out or ".", f"{os.path.basename(stem)}_{t}.png") if cli.out \
            else f"{stem}_{t}.png"
        if cli.out:
            os.makedirs(cli.out, exist_ok=True)
        with tn._open("POST", "/controlmap", body, timeout=300) as r, open(dest, "wb") as f:
            while chunk := r.read(1 << 16):
                f.write(chunk)
        print(f"WROTE {dest}", flush=True)


if __name__ == "__main__":
    main()
