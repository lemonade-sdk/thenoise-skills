# Repair: mask-and-regenerate with the original prompt

Fix local defects (extra toes, melted fingers, artifact geometry) in an
older generation by deleting the region and letting an editing model
repaint it. Validated technique; the trick is that many servers embed the
original prompt in the PNG, so the exact words that made the image come
back for free.

1. **Copy the image; never work on the original.**
2. **Recover the request**: `exiftool -j COPY.png` → the `Generation_data`
   JSON sidecar (prompt, steps, seed — and the original model name, which
   tells you what family you're matching). If the file predates sidecars,
   ask the user or read their saved `request.json`. Do NOT carry the
   original loras into the edit: they belong to that model, which may not
   even be the one you edit with. The *prompt* is the thing worth
   recovering.
3. **Locate the defects yourself**: you can see the image — state the
   native-pixel boxes out loud (they go in the log; the user can correct
   them without re-explaining where things are).
4. **Paint them flat**: `python3 scripts/maskout.py COPY.png --out masked.png
   --box x,y,w,h [--blur 8]`. White works because it is maximally "nothing
   here"; blur feathers the seam for painterly styles.
5. **Re-edit with the recovered prompt** on an editing-capable recipe —
   the one the user has that edits well, not necessarily the one that made
   the file (loras from the original generation stay behind: they belong
   to its base model, and style drift from the edit model is normal —
   if the user misses the original look, style loras for the *edit
   recipe* can be added, chosen fresh). `make_image.py --recipe EDITABLE
   --image masked.png --prompt "$ORIGINAL" --count 2` — the ORIGINAL
   prompt, not an instruction; the model repaints holes in its own style.
   The edit canvas follows the material image (the user's picture beats
   recipe defaults).
6. **Judge crops, not whole images**: re-crop the masked regions from each
   take and compare against the defect list. Seeds differ per take —
   generate 2-3 and pick.
7. If repaints keep re-creating the defect, the prompt itself is inviting
   it — adjust the wording in that one clause and repeat; structure maps
   are the fallback (pose maps can restructure limbs; depth will happily
   preserve the wrong toes).
