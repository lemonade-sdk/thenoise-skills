#!/usr/bin/env python3
"""Cut independent clips together (storyboards, montages) — plain ffmpeg.

This is NOT make_video's chain: no hand-offs, no continuity state — each
clip stands alone and they are concatenated like edits on a timeline.
Clips are normalized to one canvas and one fps (default: the FIRST clip's;
override with --fps/--width/--height), letterboxed/padded, never cropped.
Clips without audio get silence of matching length, so the result has one
continuous audio track whenever ANY input has audio.

  stitch.py shot1.mp4 shot2.mp4 title_card.mp4 --out teaser.mp4

Requires ffmpeg + ffprobe on PATH.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed:\n{r.stderr[-600:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if v is None:
        sys.exit(f"{path}: no video stream")
    num, _, den = (v.get("r_frame_rate") or "24/1").partition("/")
    fps = (float(num) / float(den or 1)) or 24.0
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": round(fps, 4),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, help="canvas fps (default: first clip's)")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    cli = ap.parse_args()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found on PATH")

    info = [probe(c) for c in cli.clips]
    W = (cli.width or info[0]["w"]) & ~1  # h264 wants even dimensions
    H = (cli.height or info[0]["h"]) & ~1
    F = cli.fps or info[0]["fps"]
    any_audio = any(i["audio"] for i in info)

    tmp = tempfile.TemporaryDirectory(prefix="stitch_")
    sources = list(cli.clips)
    if any_audio:
        for i, inf in enumerate(info):
            if not inf["audio"]:
                filled = os.path.join(tmp.name, f"sil_{i}.mp4")
                run(["ffmpeg", "-y", "-v", "error", "-i", cli.clips[i],
                     "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                     "-c:v", "copy", "-c:a", "aac", "-shortest", filled])
                sources[i] = filled

    vf = (f"fps={F},scale={W}:{H}:force_original_aspect_ratio=decrease,"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1")
    fl, joined = [], []
    for i in range(len(sources)):
        fl.append(f"[{i}:v]{vf}[v{i}]")
        if any_audio:
            fl.append(f"[{i}:a]aresample=async=1:first_pts=0[a{i}]")
            joined.append(f"[v{i}][a{i}]")
        else:
            joined.append(f"[v{i}]")
    tail = "v=1:a=1[outv][outa]" if any_audio else "v=1:a=0[outv]"
    fl.append("".join(joined) + f"concat=n={len(sources)}:{tail}")

    cmd = ["ffmpeg", "-y", "-v", "error"]
    for s in sources:
        cmd += ["-i", s]
    cmd += ["-filter_complex", ";".join(fl), "-map", "[outv]"]
    if any_audio:
        cmd += ["-map", "[outa]", "-c:a", "aac"]
    cmd += ["-c:v", "libx264", "-crf", "18", cli.out]
    run(cmd)
    print(f"WROTE {cli.out} ({len(cli.clips)} clips -> {W}x{H}@{F:g}"
          + (", audio" if any_audio else ", silent") + ")")


if __name__ == "__main__":
    main()
