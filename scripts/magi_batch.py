"""Check MAGI prompts and build the create_tasks batch for Renoise from film.json.

  python3.11 -I magi_batch.py lint PROMPT.md [PROMPT2.md ...] [--duration 7] [--avoid tube ring]
  python3.11 -I magi_batch.py batch FILM.json SC02 SC03 ... [--tag v1] [--takes 1] [--out batch.json]

lint warns about what has cost takes before (warnings, not errors; read each one):
  - words that make MAGI hold a pose (freeze, hold still, motionless, pause ...): MAGI then animates a slideshow;
  - light words near a blade (glint, gleam, glow, flash, sparkle, shine): they become glowing trails and sparks;
  - @refs whose job is not spelled out in words (Renoise turns @mentions into plain text, so the words carry the role);
  - more than 10 image refs, or a timeline that does not end near the clip's duration;
  - the film's own words to avoid (film.json "lint_avoid", or --avoid), skipped when negated ("not a ring").
batch prints the JSON list for mcp__renoise__create_tasks and a rough cost (about 11 credits a second for MAGI-2;
always confirm with estimate_cost and get the user's OK in chat before creating tasks).
"""
import argparse, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3d_common import load_film, scene

HOLD = r"\b(freez\w*|frozen|hold(s|ing)? (still|the pose|a pose|position)|motionless|stands? still|static pose|pauses?|paused)\b"
LIGHT = r"\b(glint\w*|gleam\w*|glow\w*|flash\w*|sparkl\w*|shin(e|es|ing)|shimmer\w*|catch(es)? the light)\b"
BLADE = r"\b(blade\w*|knife|knives|badik|sword\w*|keris|steel|dagger\w*|edge)\b"
NEG = re.compile(r"\b(no|not|never|without|nor|avoid)\b[^.;:]{0,50}$", re.I)
TIME = re.compile(r"(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)\s*s\b")


def negated(text, start):
    return bool(NEG.search(text[max(0, start - 60):start]))


def lint(text, duration=None, avoid=()):
    w = []
    for m in re.finditer(HOLD, text, re.I):
        if not negated(text, m.start()):
            w.append(f"hold word '{m.group(0)}': MAGI holds poses; describe the motion that continues instead")
    for m in re.finditer(LIGHT, text, re.I):
        near = text[max(0, m.start() - 80):m.end() + 80]
        if re.search(BLADE, near, re.I) and not negated(text, m.start()):
            w.append(f"light word '{m.group(0)}' near a blade: expect a glowing trail or sparks")
    refs = re.findall(r"@((?:task|material):\d+)", text)
    for r in dict.fromkeys(refs):
        line = next(l for l in text.splitlines() if "@" + r in l)
        if len(re.sub(r"@\S+", "", line).strip(" -—:•")) < 25:
            w.append(f"@{r}: its job is not described in words on its line")
    if len(set(refs)) > 10:
        w.append(f"{len(set(refs))} image refs: MAGI-2 takes at most 10")
    ends = [float(b) for _, b in TIME.findall(text)]
    if duration and ends:
        if max(ends) > duration + 0.5: w.append(f"the timeline runs to {max(ends)} s but the clip is {duration} s")
        if max(ends) < duration - 1.0: w.append(f"the timeline ends at {max(ends)} s, {duration - max(ends):.1f} s before the clip ends: MAGI will fill or hold")
    for word in avoid:
        for m in re.finditer(r"\b" + re.escape(word) + r"\w*\b", text, re.I):
            if not negated(text, m.start()):
                w.append(f"avoid-word '{m.group(0)}': {text[max(0, m.start() - 40):m.end() + 40]!r}")
    return w, list(dict.fromkeys(refs)), len(text)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("cmd", choices=["lint", "batch"]); ap.add_argument("items", nargs="+")
ap.add_argument("--duration", type=float); ap.add_argument("--avoid", nargs="*", default=[])
ap.add_argument("--tag", default="v1"); ap.add_argument("--takes", type=int, default=1); ap.add_argument("--out")
a = ap.parse_args()

if a.cmd == "lint":
    for p in a.items:
        warns, refs, n = lint(open(p).read(), a.duration, a.avoid)
        print(f"{p}: {n} chars, refs {refs}"); [print("  WARN", x) for x in warns] or print("  clean")
    sys.exit(0)

F = load_film(a.items[0]); M = F.get("magi", {}); cast = F.get("cast", {})
batch, total = [], 0
for name in a.items[1:]:
    s = scene(F, name)
    if not s.get("prompt"): sys.exit(f"{name}: no prompt in film.json")
    text = open(s["prompt"]).read()
    d = int(s.get("duration") or min(30, max(4, math.ceil(s["t1"] - s["t0"] + s.get("offset", 0)))))
    refs = [cast[r]["ref"] if r in cast else r for r in s.get("refs", [])]
    warns, used, n = lint(text, d, F.get("lint_avoid", []) + a.avoid)
    missing = [r for r in refs if "@" + r not in text]
    extra = [r for r in used if r not in refs]
    warns += [f"ref {r} is sent but never named in the prompt" for r in missing]
    warns += [f"the prompt names @{r} but film.json does not send it" for r in extra]
    print(f"{name}: {d} s, {len(refs)} refs, {n} chars"); [print("  WARN", x) for x in warns]
    for k in range(1, a.takes + 1):
        batch.append(dict(model=M.get("model", "magi-2"), label=f"{name} {a.tag}" + (f" take{k}" if a.takes > 1 else ""),
                          duration=d, ratio=M.get("ratio", "9:16"),
                          idempotencyKey=f"{M.get('slug', 'film')}-{name}-{a.tag}-take{k}".lower(),
                          references=[dict(ref=r, role="reference_image") for r in refs], prompt=text))
        total += d * M.get("credits_per_second", 11)
out = json.dumps(batch, indent=1, ensure_ascii=False)
if a.out: open(a.out, "w").write(out); print("wrote", a.out)
else: print(out)
print(f"{len(batch)} task(s), about {total:.0f} credits (confirm with estimate_cost, then ask the user)")
