"""Score a generated take against the source window it recreates.

Reads the analyse_source shots.json (the source's cuts and motion), measures the take the same way, and writes
<out>/qa_<name>.json and <out>/qa_<name>.jpg (each source shot's key frame above the take at the same moment).

  python3.11 -I qa_take.py SHOTS.json TAKE.mp4 [--window T0 T1] [--out DIR] [--name SC02_t1]
                          [--held 0.6] [--frozen 0.35] [--cut-tol 0.2]
--window: the scene's time in the source film (the take starts at 0 and stands for T0..T1). Default: the whole clip.

What it reports, and how to read it:
  pose_change_pct  median change of the action area over half a second, as % of the source. Under ~60%: "slideshow".
  frozen           half-seconds of the take with less than --frozen (35%) of the source's median life. Any is a fail.
  per-shot motion  % of the source shot's frame change; under --held (60%) the shot is flagged "held".
  cuts             each source cut matched to the nearest take cut; off by more than --cut-tol s is flagged.
A slower, tenser scene can be fine at 60-80%; a fight should be near or above 100%.
"""
import argparse, json, os, subprocess
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("shots"); ap.add_argument("take")
ap.add_argument("--window", nargs=2, type=float, metavar=("T0", "T1")); ap.add_argument("--out"); ap.add_argument("--name")
ap.add_argument("--held", type=float, default=0.6); ap.add_argument("--frozen", type=float, default=0.35)
ap.add_argument("--cut-tol", type=float, default=0.2)
a = ap.parse_args()
S = json.load(open(a.shots))
W0, W1 = a.window if a.window else (0.0, S["duration"])
D = W1 - W0
OUT = a.out or os.path.dirname(os.path.abspath(a.take))
NAME = a.name or os.path.splitext(os.path.basename(a.take))[0]
os.makedirs(os.path.join(OUT, "thumbs"), exist_ok=True)
FPS = 25
GW, GH = (135, 240) if S["size"][1] >= S["size"][0] else (240, 135)
R0, R1, C0, C1 = int(.25 * GH), int(.92 * GH), int(.11 * GW), int(.89 * GW)       # the action area


def gray(path, t0=0.0, d=None):
    pre = (["-ss", f"{t0:.3f}"] if t0 else []) + (["-t", f"{d:.3f}"] if d else [])
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", *pre, "-i", path, "-vf", f"fps={FPS},scale={GW}:{GH},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, GH, GW).astype(np.float32)


def cuts(path, d, thr=0.10):
    err = subprocess.run(["ffmpeg", "-i", path, "-vf", f"select='gt(scene,{thr})',metadata=print", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    raw = sorted({round(float(l.split("pts_time:")[1].split()[0]), 3) for l in err.splitlines() if "pts_time:" in l})
    out = []                                     # one cut per transition: a whip or dissolve fires on several frames
    for t in raw:
        if 0.1 < t < d - 0.1 and (not out or t - out[-1] >= 0.25): out.append(t)
    return out


def pose_change(f, cut_times):
    cf = [0] + [int(c * FPS) for c in cut_times] + [len(f)]; out = []
    for x, y in zip(cf, cf[1:]):
        for i in range(x, y - 12, 12):
            out.append((round(i / FPS, 1), round(float(np.abs(f[i + 12, R0:R1, C0:C1] - f[i, R0:R1, C0:C1]).mean()), 1)))
    return out


shots = []                                       # the source shots inside the window, in take time
for s in S["shots"]:
    t0, t1 = max(s["t0"], W0), min(s["t1"], W1)
    if t1 - t0 < 0.1: continue
    k = s["key_t"] if t0 <= s["key_t"] <= t1 else (t0 + t1) / 2
    shots.append(dict(id=s["id"], t0=round(t0 - W0, 3), t1=round(t1 - W0, 3), key=round(k - W0, 3)))
fs, ft = gray(S["clip"], W0, D), gray(a.take, 0, D)
ds, dt = np.abs(np.diff(fs, axis=0)).mean(axis=(1, 2)), np.abs(np.diff(ft, axis=0)).mean(axis=(1, 2))
rows = []
for s in shots:
    i, j = int(s["t0"] * FPS), max(int(s["t1"] * FPS) - 1, int(s["t0"] * FPS) + 1)
    m_src = float(ds[i:j].mean()) if i < len(ds) else 0.0
    m_take = float(dt[i:min(j, len(dt))].mean()) if i < len(dt) else 0.0
    pct = round(100 * m_take / m_src) if m_src > 0 else None
    rows.append(dict(shot=s["id"], t0=s["t0"], t1=s["t1"], src_motion=round(m_src, 2), take_motion=round(m_take, 2),
                     motion_pct=pct, held=pct is not None and pct < 100 * a.held))
src_cuts = [s["t0"] for s in shots[1:]]
take_cuts = cuts(a.take, D)
cut_rows = []
for c in src_cuts:
    near = min(take_cuts, key=lambda x: abs(x - c)) if take_cuts else None
    off = round(near - c, 3) if near is not None else None
    cut_rows.append(dict(source=c, take=near, offset=off, ok=off is not None and abs(off) <= a.cut_tol))
pc_src, pc_take = pose_change(fs, src_cuts), pose_change(ft, take_cuts)
med_src = float(np.median([v for _, v in pc_src])) if pc_src else float("nan")
med_take = float(np.median([v for _, v in pc_take])) if pc_take else float("nan")
frozen = [t for t, v in pc_take if v < a.frozen * med_src]
res = dict(take=os.path.abspath(a.take), name=NAME, window=[W0, W1], take_duration=round(len(ft) / FPS, 2),
           pose_change_median_src=round(med_src, 1), pose_change_median_take=round(med_take, 1),
           pose_change_pct=round(100 * med_take / med_src) if med_src > 0 else None, frozen_half_seconds=frozen,
           motion_median_src=round(float(np.median(ds)), 2), motion_median_take=round(float(np.median(dt)), 2),
           motion_pct_overall=round(100 * float(np.median(dt)) / float(np.median(ds))) if np.median(ds) > 0 else None,
           shots=rows, cuts=cut_rows, take_cuts=take_cuts, src_cut_count=len(src_cuts),
           held_shots=[r["shot"] for r in rows if r["held"]], cuts_ok=sum(r["ok"] for r in cut_rows))
json.dump(res, open(os.path.join(OUT, f"qa_{NAME}.json"), "w"), indent=1)

tiles = []                                      # source key frame above the take at the same moment, per shot
for s in shots:
    for src, t, lbl in ((S["clip"], W0 + s["key"], "src"), (a.take, s["key"], "take")):
        p = os.path.join(OUT, "thumbs", f"qa_{NAME}_{s['id']:02d}_{lbl}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1",
                        "-vf", f"scale=-2:400,drawtext=text='{lbl} {t:.2f}s':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6", p])
        tiles.append(p)
n = len(shots); ins = sum((["-i", p] for p in tiles), [])
top = "".join(f"[{2 * k}:v]" for k in range(n)); bot = "".join(f"[{2 * k + 1}:v]" for k in range(n))
fc = (f"{top}hstack=inputs={n}[t];{bot}hstack=inputs={n}[b];[t][b]vstack" if n > 1 else "[0:v][1:v]vstack")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, os.path.join(OUT, f"qa_{NAME}.jpg")])
print(json.dumps(dict(name=NAME, pose_change_pct=res["pose_change_pct"], frozen=frozen, motion_pct_overall=res["motion_pct_overall"],
                      held_shots=res["held_shots"], cuts_ok=f"{res['cuts_ok']}/{len(src_cuts)}", take_cuts=take_cuts,
                      per_shot=[(r["shot"], r["motion_pct"]) for r in rows])))
