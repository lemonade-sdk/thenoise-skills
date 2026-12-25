# thenoise-skills

Agent skills, workflow scripts, and per-model prompt guides for driving a
[thenoise](https://github.com/thenoise-ai/thenoise) server.

Point it at a server with `THENOISE_URL`, or by writing the URL to
`$XDG_CONFIG_HOME/thenoise-skills/server.url` (default `http://127.0.0.1:8000`).
The address is machine-local config by design — nothing in this pack ever
records a host. The server needs no knowledge of this repo — everything
here is client-side.

## Layout

Everything an agent needs lives inside **`skills/thenoise/`** — the Agent
Skills standard requires a self-contained skill directory (installers copy
one folder, not the repo), so scripts, lib, references and guide-map are
all inside it. The repo around it is packaging for humans.

- `skills/thenoise/SKILL.md` — the router: shared ground rules and which
  medium workflow to open:
  - `workflows/image.md`, `workflows/video.md` — materials→meaning tables,
    workflows, confirm-once rules. Opened per request, never both by default.
- `skills/thenoise/scripts/` — creative verbs, each named like the user's
  request and composable through files on disk:
  - `make_video.py` — a clip, a chain, or an OPEN chain kept extendable
    across runs (plan decides; envelopes enforced)
  - `make_image.py` — generate or edit stills; `--count` for seed takes
  - `upscale.py` — enlarge a finished image, no diffusion model required
  - `controlmap.py` — canny/lineart/softedge/depth/pose maps from an image,
    no model required (feed them to edit-trained models for structure control)
  - `maskout.py` — paint image regions flat (the delete step of
    mask-and-regenerate repair); boxes come from whoever looked at the image
  - `mix_music.py` — duck/mix/replace/mute music over a video's audio
  - `stitch.py` — timeline-concatenate independent clips (storyboards,
    montages): one canvas, one fps, letterboxed, silent clips get silence
  - `extract_frame.py` — first/last/frame-at-t/contact sheet
  - `loras.py` — installed LoRA names (roles need the resident model)
  - `resolve_size.py` — arithmetic only: megapixels + ratio (+orientation)
    to pixel dimensions
  - `guides_for.py` — which prompt guides a recipe+mode needs
  - `preflight.py` — pack-maintenance tool (not part of a job workflow):
    offline self-check that guide-map.json references only files that
    exist; `--inventory` lists a server's recipes without a guide family —
    the harvest queue for pack authors, never a verdict
- `skills/thenoise/lib/` — thin client for the thenoise HTTP API
  (`client.py`). Nothing here imports the engine.
- `skills/thenoise/references/guides/` — curated prompt contracts per model
  family, harvested from official sources. `references/guides/README.md` is
  the human manifest; `skills/thenoise/guide-map.json` is the machine map
  (recipe family + mode → files).
  `references/video-profiles.json` holds the few machine facts the API does
  not report (chain envelopes, hand-off requirements).

The skill directory is read-only during work: run scripts from the user's
project dir; report skill bugs instead of patching them mid-task.

## Personalization contract

The pack ships universal technique; everything personal lives in a
`personal/` directory in the working project (never here, never committed
with the pack — add it to your `.gitignore` when a project uses it):

- `personal/preferences.md` — decisions the user has already made, prose:
  preferred recipes per medium (e.g. `editing: Qwen-Image-2.1`), default
  aspect, favorite LoRAs. Skills read it first when present and treat its
  contents as user input, not as facts about models.
- `personal/profiles/<name>.json` — a tuned combo the user likes: recipe,
  `lora_specs`, steps, anything request-shaped; passed as `--profile` to
  `make_image.py`/`make_video.py`, applied under explicit flags and checked
  against the live server (unknown recipe/lora exits 2 with near matches).
  A good job's `*.request.json` is one edit away from being a profile:
  copy `recipe` + the resolved knobs you want to keep.
- `personal/characters/<name>.md` — a recurring subject: prompt block,
  reference image paths, what worked last time.

Playbooks (`skills/thenoise/references/playbooks/`) are workflows
parameterized by these files: procedure in the pack, subject and taste
outside it.

## Guide licensing note

Guide files carry per-file `source`/`origin`/`fetched` headers; they are
functional documentation of how to use publicly released models, retained with
attribution. A few entries are snapshots of vendor documentation pages (BFL,
LTX blogs) rather than repo files — flagged in the manifest. Remove or replace
with links if redistributing verbatim is a concern.
