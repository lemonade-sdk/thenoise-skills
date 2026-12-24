---
name: video
description: Generate video on a thenoise server — a single clip or a continuous video of any target duration, with prompt contracts respected. Use for any request to make or retake a video/clip. Chaining is applied only when the target exceeds the model's single-clip envelope; the script decides.
---

# Video (thenoise)

Ground rules: the pack directory is **read-only** during work — run scripts
from the user's project dir, put `--out` there, and if the pack itself is
broken, report it to the user; never edit scripts/profiles/guides mid-task to
force a path through. One path for one clip or many: `scripts/make_video.py`;
chaining appears only when the target exceeds the model's single-clip
guidance envelope, and the plan decides that, not you. Never hand-write curl
against the job API.

## What the user handed you means what

Decide this FIRST — most creative requests arrive as *materials*, not modes:

| The user says… | Engine meaning |
|---|---|
| "start from this picture" / shows the literal opening frame | `--image` (i2v) |
| "…and it ends like THIS picture" | `--end-image` too (flf2v; model-gated, check live capabilities) |
| "this character/object/room must appear" (not a frame of it) | `--reference path` ×N (ref2v; needs `capabilities.video.ref2v`, else fall back to i2v from a generated still or describe it in the prompt and SAY so) |
| "no picture, but it should look like X" | generate the keyframe first (image recipe — a model swap: budget it) — then `--image` |
| "with this music / soundtrack" | `make_video` then `mix_music.py` (see Post) |
| "use the sound from X" | reference/replace via `mix_music.py --mode replace`; h3video also *takes* sound references per its docs |

When ambiguous between first-frame and reference ("here's my fox"), ask ONE
question: "should the video open exactly on this image, or should the fox
appear in a new scene?" — the answer picks the mode.

## Fixing takes: retake

A finished run keeps everything needed to fix itself: every link's mp4,
its `resolved` request (`link_N.resolved.json`), its chain hand-off, and
`plan.json` in the out dir.

- **"link 2 was bad"** → edit shot 2's prompt (and anything after it),
  rerun with `--retake-from 2` and the SAME `--out` and shot count: links
  before it are reused untouched, link 2 restarts from link 1's saved
  hand-off. Retaking across a seam that has no saved hand-off (an old
  run's final link) is refused with the reason.
- **"make it longer"**: if the previous run was an open chain (hand-off
  files in its `--out`), continue it with `--open-chain` / close it with
  `--close-chain` ("Open-ended length" section below). Otherwise it is a
  NEW run with the
  full (longer) shot list — say so and its cost. Never continue a
  finished video by feeding its
  last frame as a new clip's first frame: that is a pixel seam wearing a
  continuation, not one (h3's real continuation is the chain hand-off,
  which does not survive a `last` role). If the pieces genuinely stand
  alone, `stitch.py` joins them as an explicit cut — and present it as a
  cut.

Retake revalidates against `plan.json` (mode and link count must match)
and rewrites it only on success — a failed fix always leaves the state a
further fix can start from.

## Open-ended length: open chains

When the user has **no fixed duration** — "keep going", "we'll know when
we know", or they may ask for more later — do NOT pick a duration and
plan up front:

1. `python3 scripts/make_video.py --open-chain --shots one_shot.json --recipe NAME --out DIR`
   — one segment per run: the first is role `first`, every later segment
   is `mid`. Each run leaves its chain hand-off in `DIR`, so the video
   stays continuable across sessions. Chain-capable recipes only; other
   models cannot truly continue, period.
2. More → run again (same `--out`, new single-shot file). The whole
   `video.mp4` in `DIR` rebuilds itself from all links each run.
3. Satisfied (user says so, or you two land on it) → `--close-chain`
   with the final segment (role `last`). Closing is terminal: `last`
   leaves no hand-off; further content needs a fresh `--out`.

Staying open costs nothing beyond the trail cut h3 already applies to
every non-last segment — there is **no penalty for not closing**, so
when in doubt, keep the chain open. Segments are complete clips at every
moment; show the user the whole `video.mp4`, not just the newest part
(seams — audio above all — can only be judged on the whole).

## Post-production verbs (after the clip exists)

- `mix_music.py VIDEO MUSIC --mode duck|mix|replace|mute` — h3video ships a
  synced SFX bed of its own: default **duck** keeps it under the music; ask
  the user only when their request genuinely conflicts ("just my song" →
  replace).
- `extract_frame.py VIDEO --first|--last|--at T|--grid N` — end cards,
  thumbnails, contact sheets for comparing takes, and the last frame of take
  1 as the `--image` of a follow-up chain.
- `stitch.py CLIP CLIP ... --out X` — timeline-concatenate **independent**
  shots (storyboards, montages); normalizes canvas/fps, letterboxes, fills
  silence. Not a substitute for chaining when shots must be continuous.
- **Recurring workflow?** (storyboard, character sheet…) check
  `references/playbooks/README.md` — open the matching playbook only when
  the request matches.

## Workflow

1. Pick a recipe if the user didn't (`GET /models`, downloaded ones) and let
   the request drive it: wants sound / best continuity → h3video recipes;
   wan2.2 → 81-frame trained links and SVI HIGH/LOW loras on continuations
   only (first clip WITHOUT); everything else → last-frame i2v fallback,
   which drifts — say so if you use it. Model capabilities (`capabilities.video`:
   t2v/i2v/flf2v/ref2v) come from `GET /health` and only exist once a model
   is resident; LoRA NAMES are always live (`scripts/loras.py`, no model
   needed), their ROLES belong to the resident model — don't page models
   back and forth just to browse roles.
2. `python3 scripts/make_video.py --dry-run --duration S --shots shots.json
   --recipe NAME` — answers single-vs-chain, link count, and `will_send`
   (every field the recipe declares + your flags; the server never reads the
   recipe for itself) **without loading anything**. A duration the user
   *gave* you means plan up front; a duration you'd be *inventing* means
   open chain ("Open-ended length" section) instead of this step.
3. Before writing prompts, load the model's contract:
   `python3 scripts/guides_for.py RECIPE --mode t2v|i2v|ref2v` lists the
   official guide files — read them. Universal rules: one beat per prompt;
   motion and camera explicit. **Seam rules (all chaining modes):**
   - A continuation prompt's OPENING must concretely DESCRIBE the previous
     link's closing state — same subjects, positions, light, weather — and
     only then develop. It works by matching what the handed-off latents
     already contain. Meta-references are noise: the model never saw the
     last clip's *prompt*, so "continuing from the previous scene" refers
     to nothing — write the state itself, as if painting frame zero.
   - Land seams in calm: end each non-final link with motion settling and
     open on that stillness. (Soft rule — models recover well — but the
     milder the motion at the join, the lower the chance of a visible
     transition.)
   - Keep utterances (dialogue, laughs, shouts) and musical dynamics
     (crescendi, entries, resolves) away from the joins: write calm audio
     beds near seams and let new speech and musical events land in the
     middle of a segment. Per-model facts:
   - **h3video**: length envelope **4–15 s** (96–360 frames @ 24 fps, official
     model card) — the server accepts any frame count, quality does not.
     Style loras often exist in per-mode variants (a ref2v-flavored build
     of the same style alongside the base one); loras are listed live via
     `scripts/loras.py` — match the variant to the mode rather than
     assuming one lora covers both.
     Under extreme motion, reference-conditioned subjects can drift —
     invented details (a tail, an extra strap) or lost ones. Check the
     links' contact sheets before continuing a chain off a drifting
     state; a retake is cheaper than a sequel to a hallucination.
     Chains carry *sound* — write the audio bed and let new
     content arrive over a second or more; business crammed into the join's
     head breaks it. Maximize each link's length within the model's
     envelope (`--link-frames 360` for h3) — every extra link means another
     trail cut, another seam to write and another chance to lose
     continuity; frames you send are frames you get (modulo engine
     rounding; measure, don't re-plan).
   - **wan2.2**: one continuous "doing X" phrasing per 81-frame link
     (81f @ 16 fps ≈ 5 s, its trained length).
   - **ltx (2.3/2.5)**: no native chain — long content is last-frame i2v
     (fallback bullet). Single clips: the documented envelope is ~4–20 s
     @ 24 fps (97–481f at ≤1080p; 1440p/4K caps at 10 s) and the VAE
     requires **(F−1) % 8 == 0** — the planner snaps frame counts for you
     (120 → 121), so never hand-pick counts like 120 or 240 yourself.
   - **fallback (no native chain)**: re-state key identity and environment in
     every link's prompt to slow drift.
   - **step-count loras**: turbo-style loras very often carry their step
     count in the name (a lora named `…turbo4` → `--steps 4`); the scripts
     warn when
     the name and the sent step count disagree — follow the warning unless
     you know better about that specific lora.
   - **every model**: asked frame counts (and dimensions) are *requests* —
     the engine rounds them to what the model accepts, and chains also eat
     overlap frames on non-terminal links (h3 ≈ 17 per join). The
     `measured` numbers printed on each `link done` and `FINAL` line are
     ground truth; report those and never re-plan over an arithmetic
     mismatch alone.
4. CONFIRM ONCE before burning GPU minutes: one short message stating
   recipe, duration, **resolution/aspect** (say what the default is — users
   forget to specify and later regret it; when a FIRST or LAST frame was
   supplied, its canvas is the sane default and the script follows it —
   state that size). References constrain nothing.
   For word-y sizes ("4MP portrait 4:3") compute pixels with
   `scripts/resolve_size.py --mp 4 --wr 4 --hr 3` — never do the arithmetic
   in prose; "portrait" overrides the ratio's nominal direction, so hand it
   `--orientation portrait` rather than flipping numbers yourself.
   steps/loras, audio handling, and one line per planned shot's prompt;
   if the user has saved profiles (`personal/profiles/`), offer
   `--profile NAME` as the starting point.
   Ask about what the user hasn't given you; at most one round trip, then run.
5. Run: `python3 scripts/make_video.py --recipe NAME --duration S --shots
   shots.json [--image first.png] [--link-frames N] [--lora ...] --out DIR`.
   Blocking; one line per link; ends with `FINAL <path>`.
6. Report the whole `FINAL <path>`, its measured duration, AND where the
   per-link parts live — always both: seams (especially audio) can only be
   judged on the whole, while parts are what a retake reuses. Keep
   `--out DIR` if the user may want to retake a link or continue the
   story (hand-offs and per-link files live there).

## Failure

Exit 2 = re-plan: the stderr message states exactly what is needed (link
count, envelope, missing frames). Exit 3 = server/job failure — read
`out/trace.json` (plan, links done, server error) before retrying. Outputs
are handed out once by the server; never re-fetch, rerun the link instead.
