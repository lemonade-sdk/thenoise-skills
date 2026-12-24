# Playbooks

One screen per recurring creative workflow. A playbook composes existing
`scripts/` verbs and the skill materials tables — it never introduces
mechanics; when it seems to need new mechanics, that mechanic graduates to a
script instead.

Loaded lazily: open a playbook only when the user's request matches it.
User-provided subjects, characters and taste live outside the pack
(`personal/` in the working directory, see pack README); playbooks reference
them, never contain them.

- `character-sheet.md` — turn a reference image into a multi-view identity
  sheet usable as the identity anchor for later scenes
- `storyboard.md` — many independent shots cut together (teaser, montage):
  uniform canvas, per-shot generation, `stitch.py` assembly
- `repair.md` — fix local defects (wrong toes, melted hands): paint the
  region flat, re-edit with the ORIGINAL request recovered from the PNG
  sidecar
