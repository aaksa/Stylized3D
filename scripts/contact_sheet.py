"""Timestamped contact sheet of a video, or of a window of it. Two uses:
  - SOURCE TO TEXT: a frame every 0.5 s of one source scene, to write that scene as shot-by-shot text;
  - PROP / CONTINUITY AUDIT: a frame every 1/3 s of a take, cropped to the action, to count every prop, hand and
    garment frame by frame (right owner, right hand, same design, visible, no duplicate, no jump between frames).

  python3.11 -I contact_sheet.py VIDEO OUT.jpg [--t0 S] [--t1 S] [--fps 2] [--crop W:H:X:Y] [--cols 6] [--width 300]
Timestamps on the tiles are in the video's own time (t0 included), so they match the film's timeline.
"""
import argparse, math, subprocess, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from s3d_common import dur

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--t0", type=float, default=0.0); ap.add_argument("--t1", type=float)
ap.add_argument("--fps", type=float, default=2.0); ap.add_argument("--crop"); ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--width", type=int, default=300)
a = ap.parse_args()
t1 = a.t1 if a.t1 is not None else dur(a.video)
D = t1 - a.t0
n = max(1, math.ceil(D * a.fps)); cols = min(a.cols, n); rows = math.ceil(n / cols)
vf = [f"fps={a.fps}"] + ([f"crop={a.crop}"] if a.crop else []) + [
    f"scale={a.width}:-2",
    f"drawtext=text='%{{pts\\:flt\\:{a.t0:.3f}}}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6",
    f"tile={cols}x{rows}"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a.t0:.3f}", "-t", f"{D:.3f}", "-i", a.video,
                "-vf", ",".join(vf), "-frames:v", "1", "-update", "1", a.out], check=True)
print(a.out, f"{n} frames, {cols} x {rows}, {a.t0:.2f}-{t1:.2f} s")
