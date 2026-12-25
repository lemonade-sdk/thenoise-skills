#!/usr/bin/env python3
"""Put music on a video. Creative verb, pure ffmpeg — the engine generates
its own synced sound bed (h3video), so decide what the music does with it:

  --mode duck     music under the existing audio (default; sidechain: the
                  original audio — speech/sfx — pushes the music down)
  --mode mix      music + original audio at fixed gains
  --mode replace  original audio gone, music only
  --mode mute     no audio at all

Usage: mix_music.py VIDEO MUSIC --out final.mp4 [--mode duck]
       [--music-gain 0.35] [--fade 1.5]
"""
import argparse, os, shutil, subprocess, sys

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ffmpeg failed:\n{r.stderr[-500:]}", file=sys.stderr)
        sys.exit(3)

def dur(path):
    out = subprocess.run(["ffmpeg", "-i", path], capture_output=True, text=True)
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out.stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("music", nargs="?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="duck", choices=["duck", "mix", "replace", "mute"])
    ap.add_argument("--music-gain", type=float, default=0.35)
    ap.add_argument("--fade", type=float, default=1.5, help="music fade-out seconds")
    cli = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found")
    if cli.mode != "mute" and not cli.music:
        sys.exit("this mode needs a MUSIC file")

    T = dur(cli.video)
    fade = ["-af", f"afade=t=out:st={max(0, (dur(cli.music) or T) - cli.fade):.2f}:d={cli.fade}"] \
        if cli.fade and cli.music else []

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", cli.video]
    if cli.mode == "mute":
        cmd += ["-an", "-c:v", "copy", cli.out]
    elif cli.mode == "replace":
        cmd += ["-i", cli.music, "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-shortest", cli.out]
    else:
        cmd += ["-i", cli.music]
        if cli.mode == "mix":
            fl = (f"[1:a]volume={cli.music_gain}[m];"
                  f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]")
        else:  # duck
            fl = (f"[1:a]volume={cli.music_gain}[m];"
                  f"[m][0:a]sidechaincompress=threshold=0.08:ratio=8:attack=20:"
                  f"release=400[ducked];[ducked][0:a]amix=inputs=2:duration=first:"
                  f"normalize=0[a]")
        cmd += ["-filter_complex", fl, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-shortest", cli.out]
    run(cmd)
    print(f"FINAL {cli.out} ({os.path.getsize(cli.out)} bytes, mode {cli.mode}"
          + (f", music {cli.music}" if cli.music else "") + ")")

if __name__ == "__main__":
    main()
