---
name: image
description: Generate still images on a thenoise server — text-to-image, edits, takes, reference-conditioned renders, upscales and structure maps. Use for any request to make, restyle, repair or retake an image.
---

# Image (thenoise)

Ground rules: the pack directory is **read-only** during work — run scripts
from the user's project dir, put `--out` there, and if the pack itself is
broken, report it instead of editing it mid-task. Never hand-write curl
against the job API: `scripts/make_image.py` owns submit, wait, the one-shot
content fetch, and saving each job's `resolved` request beside its file (so a
picture is reproducible from disk).

## What the user handed you means what

| The user says… | Verb |
|---|---|
| "make/generate/draw X" | `make_image.py --prompt` (t2i) |
| "change this: …" / "fix the…" on a picture they gave | `make_image.py --image pic --prompt "<instruction>"` (edit; needs an edit-capable model — `/models` labels say `edit`, `capabilities.image.i2i` confirms live) |
| "put these (two, three) things in one scene" | same, `--image` ×N; first image sets output size |
| "keep this character/subject, new scene or pose" | plain edit with the REAL photo and let the server pick the reference method; on vision-only families (MOSS, krea2) this is how identity carries — genuinely hit-and-miss, set expectations, take several seeds (`--count`) |
| "same pose/composition, different subject or style" | `controlmap.py IMAGE --type depth|canny|softedge|pose`, then run an **editing-trained model** (Qwen-Image / Qwen-Image-Edit class) on the MAP with the instruction *targeting the medium*: "Turn this depth map into a photorealistic…". Verified: structure survives, no map-look leaks; maps are for structure, never identity. Do NOT hand a map to a vision-only model (MOSS class) — it will see line art and paint line art |
| "make this bigger / sharper" on a finished file | `upscale.py` — no model needed at all, works while any model is resident; in-generation growth is the different question (`--upscale` on a new render) |
| "fix this hand/toe/weird bit" on a finished image | `references/playbooks/repair.md` — mask the region flat, re-edit with the ORIGINAL prompt from the PNG sidecar |
| "give me options / a few versions" | `--count 4`: several seeds, one round trip; view them, let the user pick, rerun the winner's printed seed with refinements |
| "recurring workflow?" (character sheet, storyboard, restyle pipeline…) | check `references/playbooks/README.md` — open the matching playbook only when the request matches |
| "use the fox from the video" (or a frame of anything) | `extract_frame.py VIDEO --at T` then treat it as their picture |

## Workflow

1. Pick a recipe from `GET /models` (labels: `image`, `edit`; `size_gb` is
   the swap cost you are about to pay — say it before loading big ones).
   User taste and installed LoRAs decide the family; `scripts/loras.py` lists
   names any time, roles need the model resident.
2. `python3 scripts/guides_for.py RECIPE --mode t2i|edit` — write the prompt
   in the family's own format. The formats genuinely differ (JSON caption
   contracts, enhancer templates, terse natural language); the guide is the
   contract, not decoration.
3. `--dry-run` answers mode, job count and `will_send` — the exact request
   knobs: every field the recipe declares, with user flags on top (the server
   never reads the recipe for itself, so unlisted defaults would silently
   become the adapter's own numbers, not the recipe's).
4. CONFIRM ONCE before GPU minutes: one short message — recipe (+swap cost),
   resolution/aspect, count, loras; if the user has saved profiles
   (`personal/profiles/`), offer `--profile NAME` as the starting point.
   Word-y sizes ("make it 4MP, portrait") go through
   `scripts/resolve_size.py --mp 4 --wr 4 --hr 3 --orientation portrait` —
   the tool does the arithmetic, you do the parsing, and the returned
   `size` is what you state in the confirm.
   Ask only about what the user hasn't
   given; one round trip.
5. Run. Files land in `--out` with seeds printed and `*.request.json` kept;
   view the results yourself before declaring them good (bad composition or
   an under-trained step count is cheaper to catch here than in the user's
   reply — and say so if the recipe's own defaults seem to cause it).

Edits default their output size to the first input image; ask before
resizing an edit — silent reframe of someone's photo is the mistake users
notice. Color/finish knobs (saturation, grain, sharpening) exist
(`GET /postprocess` describes them) — pass via `--postprocess` only when the
user asks for a look.
