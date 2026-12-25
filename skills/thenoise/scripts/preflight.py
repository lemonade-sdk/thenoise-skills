#!/usr/bin/env python3
"""Pack maintenance tool — not part of any job workflow.

Default (offline): self-consistency. The skill tree satisfies the Agent
Skills importer invariants (one SKILL.md, valid frontmatter, promised
workflow files present), and guide-map.json parses with every guide file
it references existing. A stale path in that hand-edited map would
otherwise detonate mid-session inside guides_for; this catches it at edit
time. Exit 1 = the pack is broken.

--inventory (needs a server): lists which of ITS recipes have no guide
family — the harvest queue for whoever maintains this pack. It says nothing
about the pack being "correct": private or newer recipes are expected to be
uncovered.
"""
import fnmatch, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))

PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def norm(name):
    return name.lower().replace("-", "").replace(".", "").replace("_", "")

def family_of(recipe, families):
    for fam, spec in families.items():
        for pat in spec.get("recipes", {}):
            if fnmatch.fnmatch(recipe, pat):
                return fam
    nr = norm(recipe)
    cands = [(len(norm(f)), f) for f in families if norm(f) and nr.startswith(norm(f))]
    return max(cands)[1] if cands else None

def referenced_files(fams):
    referenced = set()
    for spec in fams.values():
        for key in ("default", "examples"):
            referenced.update(spec.get(key, []))
        for files in spec.get("modes", {}).values():
            referenced.update(files)
        for rs in spec.get("recipes", {}).values():
            for key in ("default", "examples"):
                referenced.update(rs.get(key, []))
            for files in rs.get("modes", {}).values():
                referenced.update(files)
    return referenced

def structure_problems():
    """Agent Skills importer invariants, checked offline: exactly one
    SKILL.md in the tree (importers glob the filename recursively — a
    vendored upstream skill file becomes a rogue skill), it opens with
    frontmatter (importers reject anything else), and the workflows the
    router promises exist."""
    problems = []
    skills = [os.path.join(r, f) for r, _, fs in os.walk(PACK)
              for f in fs if f == "SKILL.md"]
    if len(skills) != 1:
        problems.append(f"expected exactly one SKILL.md, found {len(skills)}: {skills}")
        return problems
    text = open(skills[0]).read()
    if not text.startswith("---\n") or text.count("\n---", 4, 2000) < 1:
        problems.append("SKILL.md does not open with a frontmatter block")
    for wf in ("workflows/image.md", "workflows/video.md"):
        if not os.path.isfile(os.path.join(PACK, wf)):
            problems.append(f"router promises missing {wf}")
    return problems

def main():
    problems = structure_problems()
    fams = json.load(open(os.path.join(PACK, "guide-map.json")))["families"]
    problems += [f"missing guide file: references/guides/{rel}"
                for rel in sorted(referenced_files(fams))
                if not os.path.isfile(os.path.join(PACK, "references", "guides", rel))]
    for p in problems:
        print("  !", p)

    if "--inventory" in sys.argv[1:]:
        from client import Thenoise, ThenoiseError
        tn = Thenoise()
        try:
            models = tn.get("/models")["models"]
        except ThenoiseError as e:
            print(str(e), file=sys.stderr)
            sys.exit(1)
        missing = [m["name"] for m in models if family_of(m["name"], fams) is None]
        print(f"{len(models)} recipes on {tn.url}, {len(missing)} without a guide family:")
        for r in missing:
            print("  -", r)

    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
