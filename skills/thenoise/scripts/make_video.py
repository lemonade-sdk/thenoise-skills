#!/usr/bin/env python3
"""Generate a video with thenoise: one clip or a continuous multi-link video.

Chaining is conditional, decided by plan(): the target duration stays within
the model's single-clip guidance envelope -> one job; beyond it -> links via
native chaining (h3video, wan2.2) or the last-frame i2v fallback.
Strategy facts: references/video-profiles.json. Chain hand-offs and outputs
are fetched once and kept on disk — stdout shows paths only.

shots.json: [{"prompt": "...", "negative_prompt"?: "...", "end_image"?: path,
              "seed"?: int}, ...]
Exit codes: 0 ok, 2 usage/plan mismatch (message states what is needed),
3 server/job failure (trace in out dir).
"""
import argparse, base64, json, os, shutil, subprocess, sys, time

PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PACK, "lib"))
from client import Thenoise, ThenoiseError, same_recipe, load_profile, resolve_profile_arg  # noqa: E402
from imgsize import image_size
from lorasteps import step_hint

def load_json(p):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        print(f"cannot read {p}: {e}", file=sys.stderr)
        sys.exit(2)

PROFILES = load_json(os.path.join(PACK, "references", "video-profiles.json"))

def _nk(s):
    return (s or "").lower().replace("_", "").replace("-", "")

def profile_for(engine, resident):
    """Profile resolution: recipe-name patterns win (they distinguish model
    versions sharing one adapter, like the LTX releases), then the engine name,
    matched with punctuation/case ignored (h3_video == h3video)."""
    import fnmatch
    cands = set()
    if resident:
        # recipe names carry dots themselves (Wan-2.2, LTX-2.5), so patterns
        # must be tried against the raw name and the registry-stripped one
        cands = {resident, resident.partition(".")[2]} - {""}
    for pat, key in PROFILES.get("_recipe_overrides", {}).items():
        if any(fnmatch.fnmatch(c, pat) for c in cands):
            return PROFILES.get(key)
    ne = _nk(engine)
    for k, v in PROFILES.items():
        if not k.startswith("_") and _nk(k) == ne:
            return v
    return None

def need_ffmpeg():
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH (needed for assembly/frame extraction)")

def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise ThenoiseError(f"{cmd[0]} failed: {r.stderr[-400:]}")

def snap_frames(frames, chain):
    """VAE frame laws (LTX: (F-1) % 8 == 0) — snap to nearest legal count."""
    mod, off = chain.get("frames_mod"), chain.get("frames_offset", 0)
    if not mod:
        return frames
    snapped = round((frames - off) / mod) * mod + off
    return max(snapped, off + mod)  # never below one legal period

def measure(path):
    """Actual frames/seconds as written, not as requested: the engine rounds
    frame counts to what the model accepts, and chains eat overlap frames.
    Agents must trust measurement over arithmetic, so we print measurement."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-count_frames",
                            "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames,r_frame_rate", "-of", "csv=p=0", path],
                           capture_output=True, text=True, check=True)
        n, fr = r.stdout.strip().split(",")
        if "/" in n:  # ffprobe prints stream-field order, not request order
            n, fr = fr, n
        num, _, den = fr.partition("/")
        n = int(n)
        fps = float(num) / float(den or 1)
        return n, n / fps
    except Exception:
        return None, None

def link_frames_for(cli, chain, defaults, fps):
    link_frames = cli.link_frames or chain.get("link_frames") or defaults.get("frames")
    if not link_frames:
        print("plan: cannot size links — no --link-frames, no trained link in the profile, "
              "and the live recipe defaults carry no 'frames' (this recipe is one such). "
              "Pass --link-frames; illegal counts get snapped.", file=sys.stderr)
        sys.exit(2)
    link_frames = snap_frames(link_frames, chain)
    floor = chain.get("single_min_frames")
    if floor and link_frames < floor:
        print(f"plan: links of {link_frames}f are under this model's shortest well-formed "
              f"clip ({floor}f ~ {floor/fps:.1f}s); raise --link-frames.", file=sys.stderr)
        sys.exit(2)
    cap = chain.get("single_max_frames")
    if cap and link_frames > cap:
        print(f"plan: links of {link_frames}f exceed this model's longest well-formed "
              f"clip ({cap}f ~ {cap/fps:.1f}s); lower --link-frames and add links.",
              file=sys.stderr)
        sys.exit(2)
    return link_frames

def plan(cli, profile, defaults):
    fps = cli.fps or defaults.get("fps") or 24
    chain = profile.get("chain", {})
    n = len(cli.shots)
    if cli.open_chain or cli.close_chain:
        if cli.duration:
            print("plan: open chains size their segments themselves — drop --duration "
                  "(an explicit duration means an up-front plan instead)", file=sys.stderr)
            sys.exit(2)
        if not chain.get("supported"):
            print("plan: --open-chain needs a chain-capable recipe: tensor hand-offs are "
                  "the only real continuation there is. Other models: up-front plan, or "
                  "storyboard pieces joined as explicit cuts", file=sys.stderr)
            sys.exit(2)
        return {"mode": "open-chain", "links": n,
                "frames": link_frames_for(cli, chain, defaults, fps), "fps": fps,
                "closing": bool(cli.close_chain)}
    if n == 1:
        if not cli.duration:
            # an asked clip length is honored in every mode, single included;
            # without one the engine's preference stands — never send null
            frames = cli.link_frames
            return {"mode": "single", "links": 1,
                    "frames": snap_frames(frames, chain) if frames else None,
                    "fps": fps}
        frames = snap_frames(round(cli.duration * fps), chain)
        cap = chain.get("single_max_frames")
        floor = chain.get("single_min_frames")
        if floor and frames < floor:
            print(f"plan: {cli.duration:.1f}s = {frames}f is under this model's shortest "
                  f"well-formed clip ({floor}f ~ {floor/fps:.1f}s). The server accepts any "
                  f"count; the model was not made for it. Lengthen the shot or accept "
                  f"untested quality by driving the API directly.", file=sys.stderr)
            sys.exit(2)
        if cap and frames > cap:
            link = chain.get("link_frames", cap)
            want = -(-frames // link)
            print(f"plan: {cli.duration:.1f}s = {frames}f exceeds this model's single-clip "
                  f"guidance envelope ({cap}f ~ {cap/fps:.1f}s). Either ask for less, "
                  f"or write {want} prompts for ~{link}f links "
                  f"(--link-frames sizes them where the server's chain config allows).", file=sys.stderr)
            sys.exit(2)
        return {"mode": "single", "links": 1, "frames": frames, "fps": fps}
    if not cli.duration:
        print("plan: --duration is required for multi-link plans (or use --open-chain "
              "for an extendable one)", file=sys.stderr)
        sys.exit(2)
    link_frames = link_frames_for(cli, chain, defaults, fps)
    link_s = link_frames / fps
    want = max(2, -(-cli.duration // link_s))
    if chain.get("supported"):
        if n != want:
            print(f"plan: {cli.duration}s needs {want} links at ~{link_s:.1f}s "
                  f"({link_frames}f @ {fps}fps); got {n} prompts. Rethink the shot list, "
                  f"or change --link-frames.", file=sys.stderr)
            sys.exit(2)
        return {"mode": "chain", "links": n, "frames": link_frames, "fps": fps}
    if n != want:
        print(f"plan: {cli.duration}s needs {want} links at ~{link_s:.1f}s via last-frame i2v "
              f"(no native chain here); got {n} prompts. Fallback continuity drifts — a "
              f"chain-capable recipe is preferable if you must re-plan.", file=sys.stderr)
        sys.exit(2)
    return {"mode": "frame-i2v", "links": n, "frames": link_frames, "fps": fps,
            "drift_warning": True}

def first_frame_of(mp4, dest, tmp):
    run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.1", "-i", mp4,
         "-update", "1", "-frames:v", "1", dest])

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shots", required=True, help="JSON list of shot dicts")
    ap.add_argument("--duration", type=float, help="target seconds of the final video")
    ap.add_argument("--recipe", help="recipe to load (else the resident one is used)")
    ap.add_argument("--image", help="path: the literal FIRST frame of the video (i2v)")
    ap.add_argument("--end-image", help="path: the literal LAST frame (flf2v; needs --image)")
    ap.add_argument("--reference", action="append", default=[], help="path(s): things the clip "
                    "should look like WITHOUT being frames of it (ref2v; model-gated — check "
                    "capabilities.video.ref2v live)")
    ap.add_argument("--out", default="video-job")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--steps", type=int)
    ap.add_argument("--guidance", type=float, help="guidance_scale (recipe default when omitted)")
    ap.add_argument("--output-format", default="mp4", choices=["mp4", "webm"])
    ap.add_argument("--lora", action="append", default=[], help="lora on EVERY link; pass-through "
                    "of any name/weight the server knows ('name:weight', or one JSON object "
                    "for role/component-keyed specs). Names are never interpreted here.")
    ap.add_argument("--lora-first", action="append", default=[], help="lora on the FIRST link only")
    ap.add_argument("--lora-continuation", action="append", default=[], help="lora on CONTINUATION "
                    "links only — required for wan2.2 chains (SVI HIGH/LOW, discover installed "
                    "names/roles via GET /lora); the FIRST clip must render without it")
    ap.add_argument("--link-frames", type=int, help="override the per-link frame count "
                    "(e.g. 360 for a long h3video link; 81 is the wan2.2 trained link)")
    ap.add_argument("--extra", help="raw JSON merged into every video request (escape hatch)")
    ap.add_argument("--engine", help="profile override for --dry-run when nothing is resident")
    ap.add_argument("--profile", help="personal profile JSON (recipe + loras + knobs the "
                    "user likes); applies under explicit flags, validated live")
    ap.add_argument("--retake-from", type=int, metavar="K", help="rerun links K..N reusing the "
                    "kept prefix links and link K-1's saved hand-off (prompts for K.. may change)")
    ap.add_argument("--open-chain", action="store_true", help="vague or open-ended length: each "
                    "shot is one first/mid segment, every run leaves hand-offs in --out so the "
                    "video stays extendable run after run (chain-capable recipes only)")
    ap.add_argument("--close-chain", action="store_true", help="append the shots to the open "
                    "chain in --out as its FINAL segment (role last)")
    ap.add_argument("--dry-run", action="store_true", help="print plan + guide paths, submit nothing")
    cli = ap.parse_args()

    cli.shots = [{"prompt": s} if isinstance(s, str) else s
                 for s in load_json(cli.shots)]
    tn = Thenoise()
    profile = load_profile(tn, resolve_profile_arg(cli.profile)) if cli.profile else {}
    if profile.get("recipe") and not cli.recipe:
        cli.recipe = profile["recipe"]
    prof_fields = {k: v for k, v in profile.items() if k not in ("recipe", "notes")}
    # canvas precedence: flag > frame material (first wins over end; a
    # reference is "what to look like", never a canvas) > profile > recipe
    canvas = image_size(cli.image) if cli.image else (image_size(cli.end_image) if cli.end_image else None)
    health = tn.health()
    resident = health.get("recipe")
    target = cli.recipe or resident
    # recipe defaults are config-level (live whether or not the model is
    # resident), so the step-hint warning gets its chance BEFORE any load
    defaults = (tn.recipe(target).get("defaults") or {}) if target else {}
    eff_steps = cli.steps if cli.steps is not None else (prof_fields.get("steps")
                                                         or defaults.get("steps"))
    eff_loras = ((prof_fields.get("lora_specs") or []) + list(cli.lora)
                 + list(cli.lora_first) + list(cli.lora_continuation))
    hint = step_hint(eff_loras)
    if hint and eff_steps and hint != eff_steps:
        print(f"note: a lora's name implies {hint} steps but steps={eff_steps} would be "
              f"sent — the naming is a convention, not law, but --steps {hint} is "
              f"probably what you want.", file=sys.stderr)
    elif hint and eff_steps is None:
        print(f"note: a lora's name implies {hint} steps and nothing in the chain "
              f"(flag/profile/recipe) sets a count — the loaded model's default would "
              f"apply; pass --steps {hint} to follow the name.", file=sys.stderr)
    # loading is for the real run only; dry-run resolves everything live
    if cli.recipe and not cli.dry_run and not same_recipe(resident, cli.recipe):
        health = tn.load_model(cli.recipe)
        resident = health.get("recipe")
    # a resident model's engine only describes the target if it IS the target
    engine = cli.engine or (health.get("engine") if same_recipe(resident, target) else None)
    if not (engine or target):
        print("nothing resident and no --recipe given — pass --recipe NAME "
              "(dry-run answers without loading)", file=sys.stderr)
        sys.exit(2)
    profile = profile_for(engine, target)
    if not profile or "chain" not in profile:
        print(f"no video profile for engine '{engine}' (recipe {target}) — add one to "
              f"references/video-profiles.json or pick another recipe", file=sys.stderr)
        sys.exit(2)
    p = plan(cli, profile, defaults)
    # the plan's canvas timing is part of what gets sent; will_send must show it
    p_fields = {k: v for k, v in (("frames", p["frames"]), ("fps", p["fps"]))
                if v is not None}
    if cli.dry_run:
        lo1 = list(cli.lora) + list(cli.lora_first)
        loc = list(cli.lora) + list(cli.lora_continuation)
        if lo1 or loc:
            p_fields["lora_specs"] = lo1
            if p["links"] > 1 and loc != lo1:
                p_fields["lora_specs_continuations"] = loc
        print(json.dumps({"engine": engine or "(from recipe)", "recipe": target,
                          "would_load": bool(cli.recipe and not same_recipe(resident, cli.recipe)),
                          "will_send": {**defaults, **prof_fields,
                          **({"width": canvas[0], "height": canvas[1]} if canvas else {}),
                          **{k: v for k, v in
                                                      (("steps", cli.steps), ("guidance_scale", cli.guidance),
                                                       ("width", cli.width), ("height", cli.height))
                                                      if v is not None},
                          **p_fields},
                          **p}, default=str))
        return
    os.makedirs(cli.out, exist_ok=True)

    strategy = "chain" if p["mode"] == "open-chain" else p["mode"]
    def loras_for_link(i, shot):
        if "lora_specs" in shot:
            return shot["lora_specs"]          # per-link replace: fully explicit wins
        specs, obj = [], None
        chosen = list(cli.lora) + (cli.lora_first if i == 1 else cli.lora_continuation)
        for s in chosen:
            if s.strip().startswith(("{", "[")):
                parsed = json.loads(s)
                if isinstance(parsed, list): specs += parsed
                else:
                    obj = obj or {}
                    for k, v in parsed.items():
                        obj.setdefault(k, []).extend(v if isinstance(v, list) else [v])
            else:
                specs.append(s)
        if obj: return obj
        return specs or None

    chain_path = None  # local path of the latest hand-off (bytes never printed)
    links_out = []
    plan_path = os.path.join(cli.out, "plan.json")
    run_start = 1
    if cli.retake_from:
        old = load_json(plan_path) if os.path.exists(plan_path) else None
        if not old:
            sys.exit(f"--retake-from needs a previous run in {cli.out} (plan.json)")
        if old["mode"] != p["mode"] or old["links"] != len(cli.shots):
            sys.exit(f"retake must match the original plan (mode {old['mode']}, "
                     f"{old['links']} links); a different shot count is a new video")
        for j in range(1, cli.retake_from):
            f = os.path.join(cli.out, f"link_{j}.{cli.output_format}")
            if not os.path.exists(f):
                sys.exit(f"retake: missing kept link {f}")
            links_out.append(f)
        run_start = cli.retake_from
        if p["mode"] in ("chain", "open-chain") and run_start > 1:
            chain_path = os.path.join(cli.out, f"link_{run_start - 1}.chain.safetensors")
            if not os.path.exists(chain_path):
                sys.exit(f"no hand-off saved at that seam (a role-last link leaves none) — "
                         f"retake from a later link, or rerun the whole video")
    name_offset = 0
    if p["mode"] == "open-chain":
        old = load_json(plan_path) if os.path.exists(plan_path) else None
        if old and old.get("mode") != "open-chain":
            sys.exit(f"{cli.out} holds a {old['mode']} plan — open chains continue only "
                     f"open chains; use a fresh --out")
        if cli.close_chain and not old:
            sys.exit("--close-chain needs an open chain in --out (--open-chain first)")
        if old:
            if old.get("closed"):
                sys.exit("this chain is closed — its last segment left no hand-off; "
                         "a new video needs a fresh --out")
            name_offset = old["links"]
            for j in range(1, name_offset + 1):
                f = os.path.join(cli.out, f"link_{j}.{cli.output_format}")
                if not os.path.exists(f):
                    sys.exit(f"open chain: missing earlier link {f}")
                links_out.append(f)
            chain_path = os.path.join(cli.out, f"link_{name_offset}.chain.safetensors")
            if not os.path.exists(chain_path):
                sys.exit(f"open chain: link {name_offset} left no hand-off on disk "
                         f"({os.path.basename(chain_path)}); the server's chain endpoint "
                         f"is one-shot, so that state is gone and this chain cannot "
                         f"continue — start a fresh --out")
    new_plan = {"mode": p["mode"], "links": name_offset + len(cli.shots),
                "recipe": resident, "engine": engine,
                "fps": p.get("fps"), "frames": p.get("frames")}
    if p["mode"] == "open-chain":
        new_plan["closed"] = bool(p.get("closing"))
    try:
        for i, shot in enumerate(cli.shots, 1):
            if i < run_start:
                continue
            idx = i + name_offset
            body = {**defaults, **prof_fields, "prompt": shot["prompt"], "output_format": cli.output_format}
            if p["fps"]: body["fps"] = p["fps"]
            if p["frames"]: body["frames"] = p["frames"]
            # the recipe's numbers are read by nobody server-side (requests
            # resolve request -> marker -> adapter default), so the recipe is
            # merged in here and the user's explicit flags win on top
            for field, override in (("steps", cli.steps), ("guidance_scale", cli.guidance),
                                    ("width", cli.width), ("height", cli.height)):
                if override is not None:
                    body[field] = override
                elif canvas and field in ("width", "height"):
                    body[field] = canvas[0] if field == "width" else canvas[1]
            for k in ("negative_prompt", "seed"):
                if shot.get(k): body[k] = shot[k]
            if cli.extra: body.update(json.loads(cli.extra))
            lo = loras_for_link(i, shot)
            if lo:
                if isinstance(lo, list):
                    lo = (body.get("lora_specs") or []) + lo
                body["lora_specs"] = lo

            if strategy == "single" or (strategy != "chain" and i == 1 and strategy != "single"):
                if cli.image: body["image"] = b64(cli.image)
                if cli.end_image: body["end_image"] = b64(cli.end_image)
                if cli.reference:
                    body["references"] = [b64(p) for p in cli.reference]
            if strategy == "chain":
                if p["mode"] == "open-chain":
                    role = ("last" if (p.get("closing") and i == len(cli.shots))
                            else "first" if idx == 1 else "mid")
                else:
                    role = "first" if i == 1 else ("last" if i == len(cli.shots) else "mid")
                cont = {"role": role}
                if role != "first":
                    if not chain_path:
                        sys.exit(f"link {idx}: missing hand-off file")
                    cont["from"] = base64.b64encode(open(chain_path, "rb").read()).decode()
                else:
                    if cli.width:
                        body["width"], body["height"] = cli.width, (cli.height or body.get("height"))
                    if cli.image: body["image"] = b64(cli.image)
                body["continuation"] = cont
                if idx > 1 and strategy != "frame-i2v":
                    body.pop("image", None)
            if strategy == "frame-i2v" and links_out:
                prev = links_out[-1]
                ff = os.path.join(cli.out, f"link_{idx - 1}_lastframe.png")
                first_frame_of(prev, ff, cli.out)
                body["image"] = b64(ff)

            print(f"link {idx} [{strategy}] submitting…", flush=True)
            rec = tn.video(body)
            with open(os.path.join(cli.out, f"link_{idx}.resolved.json"), "w") as f:
                json.dump({"job": rec["id"], "resolved": rec.get("resolved")}, f, indent=2)
            mp4 = os.path.join(cli.out, f"link_{idx}.{cli.output_format}")
            tn.download(f"/jobs/{rec['id']}/content", mp4)
            links_out.append(mp4)
            n, sec = measure(mp4)
            print(f"link {idx} done -> {mp4}" + (f" ({n}f, {sec:.2f}s measured)" if n else ""),
                  flush=True)
            if strategy == "chain":
                if role == "last":
                    chain_path = None
                else:
                    ch = os.path.join(cli.out, f"link_{idx}.chain.safetensors")
                    try:
                        tn.download(f"/jobs/{rec['id']}/chain", ch)
                        chain_path = ch
                    except ThenoiseError:
                        sys.exit(f"link {idx}: server offered no hand-off — the chain "
                                 f"endpoint is one-shot; a non-last link without it means "
                                 f"nothing further can render")

        final = os.path.join(cli.out, f"video.{cli.output_format}")
        if len(links_out) == 1:
            # copy, not move: the per-link files are part of the run's
            # contract (retake and open-chain continuation read them)
            shutil.copy2(links_out[0], final)
        else:
            lst = os.path.join(cli.out, "concat.txt")
            open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in links_out))
            try:
                run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                     "-c", "copy", final])
            except ThenoiseError:
                run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, final])
        n, sec = measure(final)
        if n and cli.duration and abs(sec - cli.duration) > 0.25 * cli.duration:
            print(f"WARNING: asked {cli.duration:.1f}s, delivered {sec:.2f}s — the engine "
                  f"sizes/clamps rendered frames its own way (see per-link measured "
                  f"lines); adjust link count, not the arithmetic.", file=sys.stderr)
        print(f"FINAL {final} ({os.path.getsize(final)} bytes" +
              (f", {n}f {sec:.2f}s measured" if n else "") +
              f", {len(links_out)} links, engine {engine}, recipe {resident})")
        # plan.json only after success: a failed retake must leave the
        # plan its artifacts still match
        json.dump(new_plan, open(plan_path, "w"), indent=2)
    except (ThenoiseError, SystemExit) as e:
        if isinstance(e, SystemExit) and e.code in (0, None, 2):
            raise
        trace = {"ts": time.time(), "error": str(e), "plan": p, "links_done": links_out,
                 "engine": engine, "recipe": resident}
        tp = os.path.join(cli.out, "trace.json")
        json.dump(trace, open(tp, "w"), indent=2)
        print(f"FAILED: {e}\ntrace: {tp}", file=sys.stderr)
        sys.exit(3)

if __name__ == "__main__":
    main()
