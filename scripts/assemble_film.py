"""Assemble the whole rebuilt film from film.json: every scene's clip conformed to the film's size and fps and fitted to
its exact window (trimmed if longer, gently retimed if shorter), concatenated in order, then the film's own soundtrack,
its captions and the logo laid over the whole thing. A scene with no clip uses the source film's own picture for its
window (a placeholder), so the film is always complete and always in sync with the narration.

  python3.11 -I assemble_film.py FILM.json OUT.mp4 [--preview] [--fit auto|stretch|trim] [--no-logo] [--keep]
--preview: half size, fast encode (for review).  --keep: keep the per-scene parts folder.
"""
import argparse, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3d_common import load_film, conform, finish, dur, run

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("film"); ap.add_argument("out")
ap.add_argument("--preview", action="store_true"); ap.add_argument("--fit", default="auto")
ap.add_argument("--no-logo", action="store_true"); ap.add_argument("--keep", action="store_true")
a = ap.parse_args()
F = load_film(a.film)
S = F["scenes"]
for p, q in zip(S, S[1:]):
    if abs(q["t0"] - p["t1"]) > 0.002:
        print(f"WARNING: {p['name']} ends at {p['t1']} but {q['name']} starts at {q['t0']}: the picture will drift from the sound")
out = os.path.abspath(a.out)
tmp = tempfile.mkdtemp(prefix="film_", dir=os.path.dirname(out))
parts = []
for s in S:
    D = s["t1"] - s["t0"]; part = os.path.join(tmp, f"{s['name']}.mp4")
    note = conform(F, s.get("clip"), s["t0"], D, part, s.get("offset", 0.0), s.get("fit", a.fit))
    parts.append(part); print(f"{s['name']:<8} {s['t0']:8.3f}-{s['t1']:8.3f}  {D:6.3f}s  {note}")
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
body = os.path.join(tmp, "body.mp4")
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body])
t_start, D = S[0]["t0"], S[-1]["t1"] - S[0]["t0"]
finish(F, body, out, t_start, D, logo=not a.no_logo, preview=a.preview)
if not a.keep:
    shutil.rmtree(tmp)
print("film:", out, f"{dur(out):.2f}s", f"(parts kept in {tmp})" if a.keep else "")
