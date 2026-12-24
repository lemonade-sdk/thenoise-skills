# Storyboard → finished piece

Many **independent** shots cut together — a teaser, a montage, an ad. The
opposite of the chain workflow: no continuity tensors between shots; the
edit itself is the continuity. Use when shots differ in location/subject
and you want full per-shot control.

1. **Lock the canvas first**, before generating anything: pick size/fps
   (`resolve_size.py` for word-y specs) and pass the SAME `--width
   --height --fps` to every `make_video.py` run. Mismatched shots are
   fixable later (stitch normalizes by padding) but a uniform canvas
   never shows bars.
2. **One shot per `make_video.py` run** (single-shot mode), into one
   `shots/NN/` dir each. Shots may use different recipes if the look
   warrants it. `stitch.py` wants files, in order.
3. **Recurring subjects:** identity does not survive unrelated t2v runs.
   Either build a character sheet first (see character-sheet.md) and pass
   it as `--image` reference to each shot, or accept re-state-the-look
   prompts. Say which you chose.
4. Prompts follow each shot recipe's guides (`guides_for.py`) exactly as
   in the single-clip flow; the storyboard does not relax anything.
5. Confirm the board once: one line per shot — visual, recipe, duration —
   then generate shots. A bad shot is re-run alone; nothing else moves.
6. **Assemble:** `python3 scripts/stitch.py shots/01/final.mp4
   shots/02/final.mp4 ... --out piece.mp4` — normalizes, letterboxes
   rather than crops, keeps audio from shots that have it (silence filled
   for the rest).
7. **Sound:** if shots carry engine audio it stitches along; for a music
   bed instead, strip/mix with `mix_music.py` after assembling.

Notes
- Order is exactly the argument order. Title cards / logos are just more
  inputs (any tool that makes an mp4 qualifies).
- For a continuous single-camera take, do NOT use this playbook — use the
  chain workflow (longer videos section).
