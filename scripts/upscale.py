#!/usr/bin/env python3
"""Pixel-upscale an existing image — no diffusion model required, so this
works while any (or no) model is resident. For enlarging a finished picture;
the in-generation latent refine is a different question (make_image --upscale).

  upscale.py INPUT --out BIG.png [--name NAME] [--factor 2]

NAME comes from GET /upscalers (default: the first installed one); factor
defaults to the upscaler's own detected scale.
"""
import argparse, base64, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from client import Thenoise  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--name")
    ap.add_argument("--factor", type=float, default=0.0)
    cli = ap.parse_args()
    tn = Thenoise()
    ups = tn.get("/upscalers").get("upscalers", [])
    if not ups:
        sys.exit("no pixel upscalers installed (POST /upscalers/download fetches them)")
    name = cli.name
    if not name:
        ready = [u for u in ups if isinstance(u, dict) and u.get("downloaded", True)] or ups
        name = ready[0]["name"] if isinstance(ready[0], dict) else ready[0]
    body = {"image_b64": base64.b64encode(open(cli.input, "rb").read()).decode(),
            "pixel_upscaler": name}
    if cli.factor: body["upscale_factor"] = cli.factor
    with tn._open("POST", "/upscale", body, timeout=600) as r, open(cli.out, "wb") as f:
        while chunk := r.read(1 << 16):
            f.write(chunk)
    print(f"WROTE {cli.out} via {name} ({os.path.getsize(cli.input)} -> {os.path.getsize(cli.out)} bytes)")


if __name__ == "__main__":
    main()
