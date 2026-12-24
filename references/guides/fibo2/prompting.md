# Fibo 2.0 prompting

Curated from the official model card and the `Bria-AI/vgl` package. Fibo 2.0
does not take plain-text prompts natively — it was trained on long structured
JSON captions (Visual GenAI Language, VGL); `bria-vgl` (the package behind
Bria's API) converts short prompts and plain-language instructions into them.

## The VGL paradigm (official)

> VGL replaces vague natural-language descriptions with explicit JSON that both
> humans and machines can read. Lighting, composition, style, camera parameters
> and every object in the scene are separate, addressable fields. Generation
> becomes "render this blueprint," and editing becomes "apply this diff to the
> blueprint."

Training captions run 1000+ words. The structured format gives native
disentanglement: change camera angle, time of day or an outfit without the rest
of the scene drifting.

## Modes

| Mode | Input | Notes |
|---|---|---|
| Generate | short prompt → `bria-vgl create()` | the rewriter expands into a full caption; you get image + caption back |
| Edit | image + instruction → `modify()` | instruction is rewritten into the trained form (inspect via `scene.edit_instruction`) |
| Masked edit | image + mask + instruction | white = regenerate; mask goes to both rewriter and pipeline |
| Multi-reference | up to 4 images + instruction | refer as `<image_1>`, `<image_2>`, … in order |
| Inspire | reference image + short prompt | rewriter writes a caption borrowing subject/style/composition; pipeline never sees the image |

## Sizes

Multiples of 16 at ~1 megapixel (trained area): 1024×1024 default, 1424×800
(16:9), 1248×832 (3:2).

## Negative prompts

Fibo 2.0 uses nontrivial negative prompts, as structured captions themselves —
see `negative-prompts.json` (verbatim). T2I steers away from soft/featureless/
artifact content; edits use the empty caption the model was trained with.

## Styles

Five photographic looks for t2i (`boring_reality`, `kodak_film`, `hard_flash`,
`hazy_dreamy`, `lens_distortion`), shipped under `styles/<name>/` in the model
repo as (system_prompt.txt, user_prompt.txt, negative_prompt.json). Each style
replaces the generate prompts entirely and **must use its own negative prompt**:
the default T2I negative treats blur/haze/flare as defects and erases the film
looks. Do not combine a style with `style_preset_prompt`.

## Rewriter contracts (this directory)

`vgl-caption-system-prompt.txt`, `vgl-generate-system-prompt.txt`,
`vgl-edit-system-prompt.txt` — the actual system prompts `bria-vgl` runs per
task (Gemini-tuned by default), and `vgl-caption-schema.json` — the output JSON
schema. These are the model's prompt contract in machine-readable form.

## Notes

- Prompts encoded by Qwen3-VL-4B; VLM output resampled to 256–512 gist tokens.
- In-image text: the model "sees" each caption text drawn with bundled fonts
  (Aileron-Regular, DejaVuSans) — quote text exactly as it should render.
- Dev runs CFG (guidance ~5.0, 50 steps); Edit Turbo is the few-step variant.
- Model card mentions an official "Bria agent skill" and a VGL caption guide
  (the `Bria-AI/vgl` repo) — links gated behind the restricted model page.
