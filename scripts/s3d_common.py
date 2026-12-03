"""Shared helpers for the Stylized3D scripts: film.json loading, probing, conforming a clip to a scene window, and the
finishing pass (the film's own audio, captions and logo over the picture).

film.json lives in the run folder; every relative path in it is read from that folder. See templates/film.json.
"""
import json, os, subprocess, sys


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    if not out:
        sys.exit(f"cannot read the duration of {path}")
    return float(out)


def load_film(path):
    F = json.load(open(path))
    base = os.path.dirname(os.path.abspath(path))

    def P(p):
        if not p:
            return None
        p = os.path.expanduser(p)
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))

    F["_base"] = base
    F.setdefault("size", [1080, 1920])
    F.setdefault("fps", 30)
    for k in ("source", "captions", "fonts"):
        F[k] = P(F.get(k))
    if F.get("audio") and F["audio"] != "source":
        F["audio"] = P(F["audio"])
    if F.get("logo"):
        F["logo"]["path"] = P(F["logo"]["path"])
    for s in F.get("scenes", []):
        for k in ("clip", "prompt"):
            s[k] = P(s.get(k))
    return F


def scene(F, name):
    for s in F["scenes"]:
        if s["name"] == name:
            return s
    sys.exit(f"no scene named {name} in film.json (have: {', '.join(s['name'] for s in F['scenes'])})")


def _q(p):
    """Quote a path for an ffmpeg filter option."""
    return "'" + p.replace("\\", "\\\\").replace("'", "\\'") + "'"


def scale_crop(F):
    W, H = F["size"]
    return f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"


def conform(F, clip, t0, D, out, offset=0.0, fit="auto"):
    """Write `out`: `clip` (from `offset` s in) at the film's size and fps, exactly D seconds, no sound.
    clip None = placeholder: the source film's own picture for [t0, t0 + D], with F['placeholder_vf'] (e.g. delogo).
    fit: auto = retime only a clip that is too short; stretch = always retime to fill D; trim = never retime."""
    fps = F["fps"]
    if clip is None:
        src = ["-ss", f"{t0:.3f}", "-t", f"{D:.3f}", "-i", F["source"]]
        vf = ",".join(x for x in (F.get("placeholder_vf"), f"fps={fps}", scale_crop(F), "tpad=stop_mode=clone:stop_duration=1", f"trim=end_frame={round(D * fps)}", f"setpts=N/{fps}/TB") if x)
        note = "placeholder (source)"
    else:
        cd = dur(clip) - offset
        stretch = fit == "stretch" or (fit == "auto" and cd < D)
        factor = D / cd
        pre = f"setpts=PTS*{factor:.6f}," if stretch else ""
        src = (["-ss", f"{offset:.3f}"] if offset else []) + ["-i", clip]
        vf = f"{pre}fps={fps},{scale_crop(F)},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={round(D * fps)},setpts=N/{fps}/TB"
        note = os.path.basename(clip) + (f" retimed x{factor:.3f}" if stretch else "")
        if stretch and abs(factor - 1) > 0.15:
            note += "  WARNING: retimed more than 15%, motion will look slow or fast"
        if not stretch and cd < D - 0.05:
            note += f"  WARNING: clip is {D - cd:.2f} s short and fit=trim"
    run(["ffmpeg", "-y", "-loglevel", "error", *src, "-vf", vf, "-an", "-r", str(fps), "-frames:v", str(round(D * fps)),
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out])
    return note


def finish(F, video, out, t_start, D, logo=True, preview=False):
    """Lay the film's audio (F['audio']: a file, or "source" for the source film's own track), its captions (an .ass
    file timed to the whole film) and the logo over `video`, which shows film time [t_start, t_start + D]."""
    ins, n = ["-i", video], 1
    steps = []
    if F.get("captions"):
        fonts = f":fontsdir={_q(F['fonts'])}" if F.get("fonts") else ""
        steps.append(f"setpts=PTS+{t_start:.3f}/TB,ass={_q(F['captions'])}{fonts},setpts=PTS-{t_start:.3f}/TB")
    chain = "[0:v]" + (",".join(steps) if steps else "null") + "[c]"
    last = "[c]"
    if logo and F.get("logo"):
        L = F["logo"]
        ins += ["-i", L["path"]]
        chain += f";[{n}:v]scale=-1:{L.get('height', 52)}[lg];{last}[lg]overlay={L.get('x', 'W-w-40')}:{L.get('y', 150)}[l]"
        last, n = "[l]", n + 1
    W, H = F["size"]
    tail = f",scale={W // 2}:{H // 2}" if preview else ""
    chain += f";{last}format=yuv420p{tail}[v]"
    amap = []
    a = F.get("audio")
    if a:
        ins += ["-ss", f"{t_start:.3f}", "-t", f"{D:.3f}", "-i", F["source"] if a == "source" else a]
        amap = ["-map", f"{n}:a", "-c:a", "aac", "-b:a", "256k"]
    enc = ["-preset", "veryfast", "-crf", "23"] if preview else ["-preset", "slow", "-crf", "17"]
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", chain, "-map", "[v]", *amap,
         "-c:v", "libx264", *enc, "-r", str(F["fps"]), "-t", f"{D:.3f}", "-movflags", "+faststart", out])
