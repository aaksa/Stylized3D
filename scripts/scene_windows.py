"""Group the source's shots into the film's scenes: each scene's window, the cuts inside it and the narration words
spoken over it. This is the frame every later step works to: one AI clip per scene, exactly as long as its window.

  python3.11 -I scene_windows.py SHOTS.json OUT.json --scene SC01 0 13.033 --scene SC02 13.033 19.2 ... [--words WORDS.json]
  python3.11 -I scene_windows.py SHOTS.json OUT.json --scenes-file scenes.txt [--words WORDS.json]
scenes.txt: one "NAME T0 T1" per line. WORDS.json: word timings, a list of {w|word, s|start, e|end} (or {"words": [...]}).
Choose scene boundaries on story beats that fall on (or near) a source cut, and never in the middle of a spoken word.
"""
import argparse, json

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("shots"); ap.add_argument("out")
ap.add_argument("--scene", nargs=3, action="append", metavar=("NAME", "T0", "T1"), default=[])
ap.add_argument("--scenes-file"); ap.add_argument("--words")
a = ap.parse_args()
S = json.load(open(a.shots))
scenes = [(n, float(x), float(y)) for n, x, y in a.scene]
if a.scenes_file:
    scenes += [(l.split()[0], float(l.split()[1]), float(l.split()[2])) for l in open(a.scenes_file) if l.strip() and not l.startswith("#")]
words = []
if a.words:
    W = json.load(open(a.words)); W = W.get("words", W) if isinstance(W, dict) else W
    words = [(float(w.get("s", w.get("start"))), float(w.get("e", w.get("end"))), w.get("w", w.get("word"))) for w in W]
cut_times = [s["t0"] for s in S["shots"][1:]]
res = {}
for name, t0, t1 in sorted(scenes, key=lambda x: x[1]):
    cuts = [[round(max(s["t0"], t0), 3), round(min(s["t1"], t1), 3)] for s in S["shots"] if min(s["t1"], t1) - max(s["t0"], t0) > 0.05]
    ws = [(s, w) for s, e, w in words if t0 <= s < t1]
    split = [w for s, e, w in words if s < t0 < e or s < t1 < e]
    near = lambda t: min((abs(c - t) for c in cut_times), default=None)
    res[name] = dict(t0=t0, t1=t1, dur=round(t1 - t0, 3), cuts=cuts, narration=" ".join(w for _, w in ws),
                     words=[[round(s, 3), w] for s, w in ws],
                     notes=[f"boundary splits the word '{w}'" for w in split] +
                           [f"{'start' if t == t0 else 'end'} is {near(t):.2f} s from the nearest source cut"
                            for t in (t0, t1) if near(t) is not None and 0.05 < near(t) and t not in (0, S['duration'])])
json.dump(res, open(a.out, "w"), indent=1, ensure_ascii=False)
for n, r in res.items():
    print(f"{n:<6} {r['t0']:8.3f}-{r['t1']:8.3f} {r['dur']:6.2f}s  {len(r['cuts'])} shots  {r['narration'][:70]}", *r["notes"], sep="\n   " if r["notes"] else "")
