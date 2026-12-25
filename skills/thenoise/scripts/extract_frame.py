#!/usr/bin/env python3
"""Grab stills from a video. Creative verb, pure ffmpeg.

  extract_frame.py VIDEO --first        -> first frame
  extract_frame.py VIDEO --last         -> last frame (hand-off for i2v fallback,
                                           "freeze on this ending" posters)
  extract_frame.py VIDEO --at 3.5       -> frame at t seconds
  extract_frame.py VIDEO --grid 9       -> contact sheet (review/compare takes)

--out defaults beside the video. --last uses ffmpeg sseof."""
import argparse, os, shutil, subprocess, sys

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ffmpeg failed:\n{r.stderr[-400:]}", file=sys.stderr)
        sys.exit(3)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--first", action="store_true")
    g.add_argument("--last", action="store_true")
    g.add_argument("--at", type=float)
    g.add_argument("--grid", type=int, help="N-frame contact sheet")
    ap.add_argument("--out")
    cli = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found")
    stem = os.path.splitext(cli.video)[0]
    out = cli.out or (f"{stem}_{'grid' if cli.grid else 'frame'}.png")

    if cli.grid:
        run(["ffmpeg", "-y", "-v", "error", "-i", cli.video,
             "-vf", f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,0.5)',"
                    f"scale=320:-1,tile={cli.grid}x1:padding=4",
             "-frames:v", "1", out])
    elif cli.first:
        run(["ffmpeg", "-y", "-v", "error", "-i", cli.video,
             "-frames:v", "1", out])
    elif cli.last:
        run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.1", "-i", cli.video,
             "-update", "1", "-frames:v", "1", out])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(cli.at), "-i", cli.video,
             "-frames:v", "1", out])
    print(out)

if __name__ == "__main__":
    main()
