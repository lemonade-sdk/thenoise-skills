#!/usr/bin/env python3
"""Generate or edit still images on a thenoise server.

  make_image.py --prompt "a fox in snow" --recipe Anima-Base --out out/
  make_image.py --image photo.jpg --prompt "give it a red scarf" --recipe ... --out out/
  make_image.py --prompts prompts.json --recipe ... --count 4 --out out/

Passing --image turns the run into an edit (instruction-editing on an
editing-capable model); everything else is the same body. --count draws N
seeds per prompt (a comparison sheet — cheaper than another prompt round
trip). Seeds actually used are printed; every job's `resolved` request is
saved next to its file so a good picture is reproducible from disk alone.

Requests resolve request → checkpoint marker → model default: fields you omit
are the model's answer, so consult the live defaults (printed with --dry-run)
rather than guessing numbers here.
"""
import argparse, base64, json, os, re, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from client import Thenoise, ThenoiseError, same_recipe, load_profile, resolve_profile_arg  # noqa: E402
from lorasteps import step_hint
from imgsize import image_size


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48] or "image"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--prompt", help="one prompt")
    src.add_argument("--prompts", help="JSON file: list of prompt strings or dicts with prompt + request fields")
    ap.add_argument("--image", action="append", default=[], help="path(s): makes this an EDIT; "
                    "first image sets output size when width/height are omitted")
    ap.add_argument("--ref-method", help="escape hatch only: the server auto-detects the "
                    "right method from the checkpoint almost always; set only when you "
                    "know better (index, index_timestep_zero, vision)")
    ap.add_argument("--recipe", help="recipe to load (else the resident one is used)")
    ap.add_argument("--out", default="image-job")
    ap.add_argument("--count", type=int, default=1, help="seeds drawn per prompt (comparison takes)")
    ap.add_argument("--seed", type=int, help="base seed; N seeds = seed..seed+N-1 (default: random)")
    ap.add_argument("--width", type=int); ap.add_argument("--height", type=int)
    ap.add_argument("--steps", type=int); ap.add_argument("--guidance", type=float)
    ap.add_argument("--sampler")
    ap.add_argument("--negative", help="negative prompt (a silent no-op when the "
                    "guidance_scale is <= 1 — CFG off — as on distilled recipes")
    ap.add_argument("--upscale", action="store_true", help="the model's latent upscale + refine pass")
    ap.add_argument("--pixel-upscaler", help="run this pixel upscaler after decode (name from GET /upscalers)")
    ap.add_argument("--postprocess", help="raw JSON for the colour/finish knobs (GET /postprocess describes them)")
    ap.add_argument("--lora", action="append", default=[], help="lora spec passthrough, e.g. style:0.8")
    ap.add_argument("--output-format", default="png", choices=["png", "webp", "avif"])
    ap.add_argument("--extra", help="raw JSON merged into every request (escape hatch)")
    ap.add_argument("--profile", help="personal profile JSON (recipe + loras + knobs the "
                    "user likes); applies under explicit flags, validated live")
    ap.add_argument("--dry-run", action="store_true", help="print live defaults and the plan; load nothing, render nothing")
    ap.add_argument("--timeout", type=float, default=1800)
    cli = ap.parse_args()

    if cli.prompt:
        prompts = [{"prompt": cli.prompt}]
    else:
        raw = json.load(open(cli.prompts))
        prompts = [{"prompt": p} if isinstance(p, str) else dict(p) for p in raw]
    if not prompts:
        sys.exit("no prompts")

    tn = Thenoise()
    profile = load_profile(tn, resolve_profile_arg(cli.profile)) if cli.profile else {}
    if profile.get("recipe") and not cli.recipe:
        cli.recipe = profile["recipe"]
    prof_fields = {k: v for k, v in profile.items() if k not in ("recipe", "notes")}
    health = tn.health()
    resident = health.get("recipe")
    target = cli.recipe or resident
    # recipe numbers come from the recipe: /health defaults are the MODEL's,
    # which is exactly the level the recipe exists to overrule
    defaults = (tn.recipe(target).get("defaults") or {}) if target else {}
    eff_steps = cli.steps if cli.steps is not None else (prof_fields.get("steps")
                                                         or defaults.get("steps"))
    hint = step_hint(list(cli.lora) + list(prof_fields.get("lora_specs") or []))
    if hint and eff_steps and hint != eff_steps:
        print(f"note: a lora's name implies {hint} steps but steps={eff_steps} would be "
              f"sent — the naming is a convention, not law, but --steps {hint} is "
              f"probably what you want.", file=sys.stderr)
    elif hint and eff_steps is None:
        print(f"note: a lora's name implies {hint} steps and nothing in the chain "
              f"(flag/profile/recipe) sets a count — the loaded model's default would "
              f"apply; pass --steps {hint} to follow the name.", file=sys.stderr)
    caps = (health.get("capabilities") or {}).get("image") or {}
    if cli.recipe and not cli.dry_run and not same_recipe(resident, cli.recipe):
        print(f"loading {cli.recipe} …", flush=True)
        health = tn.load_model(cli.recipe)
        caps = (health.get("capabilities") or {}).get("image") or {}
    if not target:
        sys.exit("nothing resident and no --recipe given")

    if cli.image and not (caps.get("i2i") or caps.get("t2i")):
        print(f"warning: resident model ({target}) reports no image editing capability", file=sys.stderr)
    if cli.dry_run:
        will = {**defaults, **prof_fields}
        if cli.image:  # edit input is the canvas: material > profile > recipe
            m = image_size(cli.image[0])
            if m:
                if cli.width is None: will["width"] = m[0]
                if cli.height is None: will["height"] = m[1]
        for k, v in (("steps", cli.steps), ("guidance_scale", cli.guidance),
                     ("width", cli.width), ("height", cli.height)):
            if v is not None: will[k] = v
        print(json.dumps({"recipe": target, "would_load": bool(cli.recipe and not same_recipe(resident, cli.recipe)),
                          "mode": "edit" if cli.image else "t2i", "capabilities": caps,
                          "will_send": will,
                          "count": cli.count, "jobs": len(prompts) * cli.count}, default=str))
        return

    endpoint = "/jobs/edit" if cli.image else "/jobs/text2image"
    os.makedirs(cli.out, exist_ok=True)
    results, failures = [], []
    for i, item in enumerate(prompts):
        base = dict(item)
        prompt = base.pop("prompt", "")
        for run in range(cli.count):
            body = {**defaults, **prof_fields, **base, "prompt": prompt}
            if cli.image:
                body["image"] = [base64.b64encode(open(p, "rb").read()).decode() for p in cli.image]
            if cli.ref_method: body["ref_method"] = cli.ref_method
            if cli.seed is not None: body["seed"] = cli.seed + run
            # the recipe is merged underneath everything (the server never
            # reads it from the recipe); explicit flags and per-prompt dicts
            # win on top
            for field, override in (("steps", cli.steps), ("guidance_scale", cli.guidance),
                                    ("width", cli.width), ("height", cli.height)):
                if override is not None: body[field] = override
            if cli.sampler: body["sampler"] = cli.sampler
            if cli.negative: body["negative_prompt"] = cli.negative
            if cli.upscale: body["upscale"] = True
            if cli.pixel_upscaler: body["pixel_upscaler"] = cli.pixel_upscaler
            if cli.postprocess: body.update(json.loads(cli.postprocess))
            if cli.lora or prof_fields.get("lora_specs"):
                base_loras = body.get("lora_specs") or []
                body["lora_specs"] = base_loras + cli.lora if isinstance(base_loras, list) else cli.lora or base_loras
            if cli.image:
                # the user's picture IS the canvas: material overrides
                # profile/recipe sizes; engines that would inherit anyway
                # just get told, and those that use defaults stay honest
                m = image_size(cli.image[0])
                if m:
                    if cli.width is None: body["width"] = m[0]
                    if cli.height is None: body["height"] = m[1]
            if cli.extra: body.update(json.loads(cli.extra))
            body["output_format"] = cli.output_format

            tag = f"{i:02d}" if len(prompts) > 1 else ""
            if cli.count > 1: tag += f"_take{run + 1}"
            stem = f"image{('_' + tag) if tag else ''}_{slug(prompt)}"
            try:
                job = tn.post(endpoint, body, timeout=300)["id"]
                rec = tn.wait_job(job, timeout=cli.timeout)
                resolved = rec.get("resolved") or {}
                ext = {"webp": "webp", "avif": "avif"}.get(cli.output_format, "png")
                dest = os.path.join(cli.out, f"{stem}.{ext}")
                tn.download(f"/jobs/{job}/content", dest)
                with open(os.path.join(cli.out, stem + ".request.json"), "w") as f:
                    json.dump({"job": job, "endpoint": endpoint, "resolved": resolved}, f, indent=2)
                results.append({"file": dest, "seed": resolved.get("seed"),
                                "size": [resolved.get("width"), resolved.get("height")],
                                "steps": resolved.get("steps")})
                print(f"WROTE {dest}  seed={resolved.get('seed')} "
                      f"{resolved.get('width')}x{resolved.get('height')} steps={resolved.get('steps')}", flush=True)
            except ThenoiseError as e:
                failures.append({"prompt": prompt[:80], "take": run + 1, "error": str(e)})
                print(f"FAILED take {run + 1} of prompt {i}: {e}", file=sys.stderr, flush=True)
    print(json.dumps({"out": cli.out, "made": len(results), "failed": len(failures)}, default=str))
    if failures and not results:
        sys.exit(3)


if __name__ == "__main__":
    main()
