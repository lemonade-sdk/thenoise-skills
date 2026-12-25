"""Step counts that LoRA names imply ("turboN", "Nsteps").

Convention, not law — these loras very often bake in the step count, but
nothing in the server validates it. Scripts WARN when the effective step
count disagrees with a named hint; the driver decides.
"""
import re

_PAT = re.compile(r"(?:turbo[^0-9]*([0-9]+))|(?:([0-9]+)\s*_?steps?)", re.I)


def step_hint(specs):
    """First step count implied by any spec's name; specs are names or dicts."""
    for s in specs or []:
        name = s if isinstance(s, str) else str(s.get("name", ""))
        m = _PAT.search(name)
        if m:
            return int(next(g for g in m.groups() if g))
    return None
