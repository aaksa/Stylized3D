"""Put one rebuilt scene back into the film to judge it in context: the clip conformed to the film's size and fps and
fitted to the scene's window, with the film's own audio, captions and logo for that window.

  python3.11 -I assemble_scene.py FILM.json SCENE OUT.mp4 [--clip TAKE.mp4] [--offset S] [--fit auto|stretch|trim]
  python3.11 -I assemble_scene.py FILM.json --window T0 T1 --clip TAKE.mp4 OUT.mp4
SCENE is a name from film.json; --clip overrides its clip (to try a new take before writing it into film.json).
"""
import argparse, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3d_common import load_film, scene, conform, finish

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("film"); ap.add_argument("rest", nargs="+", help="SCENE OUT.mp4, or OUT.mp4 with --window")
ap.add_argument("--clip"); ap.add_argument("--offset", type=float); ap.add_argument("--fit", default=None)
ap.add_argument("--window", nargs=2, type=float, metavar=("T0", "T1"))
ap.add_argument("--no-logo", action="store_true"); ap.add_argument("--preview", action="store_true")
a = ap.parse_args()
F = load_film(a.film)
if a.window:
    t0, t1 = a.window; out = a.rest[-1]; s = {}
else:
    if len(a.rest) != 2: ap.error("give SCENE OUT.mp4")
    s = scene(F, a.rest[0]); t0, t1, out = s["t0"], s["t1"], a.rest[1]
clip = os.path.abspath(a.clip) if a.clip else s.get("clip")
off = a.offset if a.offset is not None else (0.0 if a.clip else s.get("offset", 0.0))
fit = a.fit or s.get("fit", "auto")
D = t1 - t0
part = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False, dir=os.path.dirname(os.path.abspath(out))).name
note = conform(F, clip, t0, D, part, off, fit)
finish(F, part, out, t0, D, logo=not a.no_logo, preview=a.preview)
os.remove(part)
print(out, f"film {t0:.3f}-{t1:.3f} ({D:.3f} s)", note)
