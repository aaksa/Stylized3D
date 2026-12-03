"""Step 1: analyse the source animation (any clip: a Roblox Studio capture, a Blender render, a screen recording).

Writes <out>/shots.json, the contract every later stage reads:
  clip: path, fps, duration, size
  shots[]: id, t0, t1, dur, frames, motion (mean frame change, 0-255), peak_t (the busiest moment), key_t (the frame to
           pose and redraw: the peak, nudged off the cut), thumb (path), camera ("static" / "moving", from the border pixels),
           action: "" (filled in by a person or a vision model in stage 1b)
and <out>/contact.jpg: every shot's key frame in a row, labelled.

  python3.11 -I analyze_source.py CLIP.mp4 OUT_DIR [--cut 0.10] [--min-shot 0.25]
"""
import argparse, json, os, subprocess
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("clip"); ap.add_argument("out")
ap.add_argument("--cut", type=float, default=0.10, help="ffmpeg scene-change threshold (lower finds more cuts)")
ap.add_argument("--min-shot", type=float, default=0.25, help="merge shots shorter than this many seconds")
A = ap.parse_args()
CLIP, OUT, CUT, MIN_SHOT = A.clip, A.out, A.cut, A.min_shot
os.makedirs(os.path.join(OUT, "thumbs"), exist_ok=True)

probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
    "stream=width,height,r_frame_rate:format=duration", "-of", "json", CLIP], capture_output=True, text=True).stdout)
st = probe["streams"][0]; num, den = map(int, st["r_frame_rate"].split("/")); fps = num / den
W, H = 96, int(96 * st["height"] / st["width"])
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", CLIP, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
n = len(fr); diff = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))                  # frame-to-frame change

# cuts: the scene-change score from ffmpeg (histogram based), which is robust to fast motion inside a shot
sc = subprocess.run(["ffmpeg", "-i", CLIP, "-vf", f"select='gt(scene,{CUT})',metadata=print", "-f", "null", "-"], capture_output=True, text=True).stderr
cuts = sorted({round(float(l.split("pts_time:")[1].split()[0]) * fps) for l in sc.splitlines() if "pts_time:" in l})
bounds = [0]
for c in cuts:
    if c - bounds[-1] >= MIN_SHOT * fps and n - c >= MIN_SHOT * fps: bounds.append(c)
bounds.append(n)

shots = []
for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
    seg = diff[a:max(a + 1, b - 1)]
    pad = min(3, (b - a) // 4)                                                      # never pick a frame on the cut itself
    inner = diff[a + pad:max(a + pad + 1, b - 1 - pad)]
    peak = a + pad + int(np.argmax(inner)) if len(inner) else a
    border = np.concatenate([fr[a:b, :4, :].ravel(), fr[a:b, -4:, :].ravel()]).reshape(b - a, -1) if b - a > 1 else None
    cam = "moving" if border is not None and np.abs(np.diff(border, axis=0)).mean() > 2.0 else "static"
    key = min(max(peak, a + pad), b - 1 - pad)
    thumb = os.path.join(OUT, "thumbs", f"shot{i + 1:02d}_key.jpg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{key / fps:.3f}", "-i", CLIP, "-frames:v", "1", "-q:v", "2", thumb])
    shots.append(dict(id=i + 1, t0=round(a / fps, 3), t1=round(b / fps, 3), dur=round((b - a) / fps, 3), frames=b - a,
                      motion=round(float(seg.mean()), 2), peak_t=round(peak / fps, 3), key_t=round(key / fps, 3),
                      thumb=os.path.relpath(thumb, OUT), camera=cam, action=""))

res = dict(clip=os.path.abspath(CLIP), fps=round(fps, 3), duration=round(n / fps, 3), size=[st["width"], st["height"]],
           motion_median=round(float(np.median(diff)), 2), shots=shots)
json.dump(res, open(os.path.join(OUT, "shots.json"), "w"), indent=1)
lab = ";".join(f"[{k}:v]scale=-1:420,drawtext=text='{s['id']}  {s['t0']:.2f}-{s['t1']:.2f}s':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6[v{k}]"
               for k, s in enumerate(shots))
ins = sum((["-i", os.path.join(OUT, s["thumb"])] for s in shots), [])
fc = (lab + ";" + "".join(f"[v{k}]" for k in range(len(shots))) + f"hstack=inputs={len(shots)}") if len(shots) > 1 else lab[:-len("[v0]")]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, os.path.join(OUT, "contact.jpg")])
print(json.dumps(dict(shots=len(shots), duration=res["duration"], motion_median=res["motion_median"],
                      cuts=[s["t0"] for s in shots[1:]]), indent=None))
