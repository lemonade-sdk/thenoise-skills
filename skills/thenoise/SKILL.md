---
name: thenoise
description: Generate images and video on a thenoise inference server — text-to-image, edits, repairs, takes and retakes; single clips or continuous video of any duration; upscales, structure maps, frames and assembly. Use for any request to make, restyle, repair or retake an image or video.
---

# thenoise

One server, two media. Before anything else, open the workflow file for
the medium the request is about (relative to this skill directory):

| The request is about… | Read |
|---|---|
| an image — make, edit, restyle, repair, upscale, options | `workflows/image.md` |
| a video — clip, continuous film, retake, soundtrack, frames | `workflows/video.md` |
| both ("animate this still", "give me the poster too") | both, image workflow first — its output is the video's material |

A mixed job is two workflows sharing files, never one blended procedure.

Shared ground rules, whatever the medium:

- The skill directory is **read-only** during work: run scripts from the
  user's project dir, put `--out` there, and if the skill itself seems
  broken, report it — never edit scripts/profiles/guides mid-task to force
  a path through.
- Never hand-write curl against the job API. The scripts own submit, wait,
  the one-shot content fetch, retries and bookkeeping; their printed
  `measured`/`FINAL`/`WROTE` lines are ground truth over arithmetic.
- Everything resolves through `GET /models` + `GET /health` live: recipes,
  capabilities, LoRA names. Guides are contracts, not decoration —
  `scripts/guides_for.py RECIPE --mode M` lists them per prompt mode.
- Confirm once before GPU minutes (one short message, one round trip),
  then run. Report where results AND their parts/requests were saved.
