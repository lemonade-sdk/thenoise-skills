#!/usr/bin/env python3
"""Print the guide files to load for a given recipe (or the resident model)
and request mode(s), from guide-map.json. Usage:
  guides_for.py [RECIPE] [--mode t2v] [--mode ref2v] ...
No args: uses the resident model and prints all modes."""
import fnmatch, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from client import Thenoise, bare_recipe  # noqa: E402

PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def norm(s): return s.lower().replace("-", "").replace(".", "").replace("_", "")

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    modes = [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == "--mode"]
    name = args[0] if args else Thenoise().get("/health")["recipe"]
    if not name:
        sys.exit("no recipe given and nothing resident")
    bare = bare_recipe(name)
    fams = json.load(open(os.path.join(PACK, "guide-map.json")))["families"]
    spec, fam = None, None
    for f, s in fams.items():
        for pat in s.get("recipes", {}):
            if fnmatch.fnmatch(bare, pat):
                spec, fam = dict(s, **s["recipes"][pat]), f
                break
        if spec: break
    if spec is None:
        nr = norm(bare)
        cand = max(((norm(f), f, s) for f, s in fams.items() if nr.startswith(norm(f))), default=None)
        if not cand:
            sys.exit(f"{name}: no guide-map entry — add one or check references/guides/README.md")
        fam, spec = cand[1], cand[2]
    files = list(spec.get("default", []))
    if modes:
        for m in modes:
            files += spec.get("modes", {}).get(m, [])
    else:
        for m, fs in spec.get("modes", {}).items():
            for x in fs:
                files.append(x if x in files else f"[{m}] {x}")
        files = [f.split("] ", 1)[-1] for f in files]
    if spec.get("note"): print(f"note: {spec['note']}")
    for f in dict.fromkeys(files):
        p = os.path.join(PACK, "references", "guides", f)
        print(p if os.path.isfile(p) else f"MISSING: {p}")

if __name__ == "__main__":
    main()
