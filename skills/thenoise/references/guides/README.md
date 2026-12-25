# Prompt guides

Per-model prompt-writing knowledge, harvested from official sources. One directory
per recipe family (names match `recipes/` exactly). Every file carries a header
line: `source` (upstream URL), `origin` (official | unofficial | translation),
`fetched` date, and caveats. Files are verbatim unless the header says otherwise.

Not served by the engine (for now); consumers are agents and tooling.

| family | guides | origin | notes |
|---|---|---|---|
| anima | `prompting.md` | official (model README) | Danbooru/Gelbooru tag grammar, quality/safety prefixes, negative example, `@artist` rule, tag order, natural-language rules |
| fibo2 | `prompting.md` `negative-prompts.json` `vgl-{caption,generate,edit}-system-prompt.txt` `vgl-caption-schema.json` | official | plain text is not the native format — VGL structured-JSON captions are; rewriter system prompts, caption schema and the (structured!) negative prompts preserved verbatim; `Bria-AI/vgl` is the full machinery upstream |
| flux | `prompting-flux2.md` | official (BFL docs) | FLUX.2 pro/max page; applies to Klein minus API-only bits |
| flux3 | — | — | inherits the FLUX.2 guide, unverified |
| h3image | `prompt-writing.md` `t2i-reference.txt` `edit-reference.txt` | official | MiniMax ships this as an Agent Skill upstream; kept as a guide under a non-SKILL name so skill importers don't pick it up |
| h3video | `prompt-writing.md` `t2v-i2v-flf2v-prompt-guide.md` `ref2v-prompt-guide.md` | official | the prompt-writing file is upstream's SKILL.md (renamed so skill importers skip it); the two guides are the upstream `references/base-en.txt` / `ref-en.txt`; note: ref2v is a LoRA of the base checkpoint in the local recipes, and the two guide modes coexist on one model |
| hunyuan3d2.1 | — | — | no text-prompt input; image-conditioned pipeline |
| ideogram | `prompting.md` `magic-prompt-v1.txt` | official | **plain text is not accepted** — JSON caption schema required; `magic-prompt-v1.txt` is the official plain→JSON rewriter |
| krea2 | `prompting.md` `expansion-system-prompt.txt` | official | official LLM-expansion system prompt included |
| ltx2.3 | `t2v-system-prompt.txt` `i2v-system-prompt.txt` `prompting-guide.md` | official | TE prompts are the model's in-code contract; blog guide is the LTX-2 legacy page |
| ltx2.5 | `t2v-system-prompt.txt` `i2v-system-prompt.txt` `prompting-guide-multishot.md` `lighting-prompt-guide.md` | official | the multishot post is *the* 2.5 guide |
| mageflow | — | — | no official prompting guide exists; removed as low-value |
| ming-image | `prompting.md` `t2i-rewriter-system-prompt.txt` `layer-rigging-rewriter-system-prompt.txt` `structured-prompt-example.json` `layer-samples.txt` | official | Figma-style JSON captions; official rewriter prompts and worked examples shipped in the repo |
| moss-image | `userguide.md` `official-skill.md` | official | OpenMOSS ships an Agent Skill upstream |
| qwen-image | `t2i-2505-system-prompt-{en,zh}.txt` `edit-2505-system-prompt-en.txt` `t2i-2512-system-prompt-{en,zh}.txt` | official | system prompts of the official enhancers, extracted from repo code; **2505 and 2512 are different guides — pick per checkpoint** |
| qwen-image2.1 | `t2i-system-prompt.txt` `edit-system-prompt.txt` `edit-example.jsonl` `README.md` | official | 2.1 is its own world again, with a full prompt-rewrite subsystem upstream |
| wan2.2 | `{t2v,i2v}_a14b_{en,zh}[_empty]_sys_prompt.txt` | official | the A14B rewriter system prompts, per mode and language; `empty` = variant used when the prompt is empty |
| zimage | `t2i-enhancer-system-prompt-zh.txt` `t2i-enhancer-system-prompt-en.txt` | official / translation | the "visionary artist trapped in a cage of logic" enhancer prompt; zh is the contract, en is an LLM working translation; Turbo ignores negative prompts (CFG-free) |

System-prompt files are what the official prompt *enhancers* run — they are the
most reliable description of each model's prompt contract, and double as ready
system prompts for a rewriter callback. Guide files are prose guidance.

Known drift risks: `flux` (pro/max page vs Klein), `flux3`, BFL/LTX docs-page
snapshots (upstream pages may have changed since `fetched`).
