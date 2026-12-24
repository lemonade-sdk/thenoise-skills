#!/usr/bin/env python3
"""List the LoRAs installed on the server.

Names come from the pool and need no model. ROLES (which component a LoRA can
be given to) belong to a model: pass RECIPE and this loads it first — a model
swap can take minutes, so browse names freely, but ask for roles only when
that recipe is about to run anyway.

Usage: loras.py [RECIPE]
"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from client import Thenoise  # noqa: E402

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    tn = Thenoise()
    recipe = args[0] if args else None
    if recipe and tn.health().get("recipe") != recipe:
        print(f"loading {recipe} …", flush=True)
        tn.load_model(recipe)
    data = tn.get("/lora")
    for name in data.get("loras", []):
        print(name)
    roles = data.get("roles")
    if roles is None:
        print(f"\n(names above; roles need a resident model — loras.py RECIPE)",
              file=sys.stderr)
    else:
        print(f"\nroles for the resident model: {', '.join(roles)}", file=sys.stderr)

if __name__ == "__main__":
    main()
