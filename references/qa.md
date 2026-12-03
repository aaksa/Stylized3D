# QA: check every take before anyone sees it

## 1 · Measure (`qa_take.py`)

```
python3.11 -I scripts/qa_take.py RUN/shots.json RUN/SC07/take_sc07_680095.mp4 --window 63.333 77.133 --name SC07_v1
→ RUN/SC07/qa_SC07_v1.json + qa_SC07_v1.jpg (source key frames above the take)
```

| Number | Good | Investigate |
|---|---|---|
| `pose_change_pct` (median action-area change per 0.5 s vs source) | fight ≥ 80%; quiet or emotional scene 50–80% | < 50% anywhere; a fight < 70% |
| `frozen_half_seconds` (spans under 35% of the source's median) | none | any: look at those exact seconds |
| per-shot `motion_pct` / `held_shots` | — | a shot under 60% that should be busy |
| `cuts_ok` | informative only | the text merges short shots on purpose, so fewer cuts is expected |

The numbers find the dead spans. Your eyes decide. A slow push-in on a face can be right at 40%.

## 2 · Look: the audit sheet

```
python3.11 -I scripts/contact_sheet.py TAKE.mp4 RUN/SC07/audit.jpg --fps 3 --crop 1080:1250:0:420
```
Read it frame by frame. For a span with a clinch, a spin or an overhead, take it again at `--fps 6` over just that span.
Check:
- **Hero prop:** how many, in whose hand, which hand, the same design, visible, no jumps between frames.
- **Hands:** four arms and four hands for two people; every hand attached to a sleeve of the right colour; every hand
  has a job.
- **Garment:** worn and behaving like cloth, with no banner, curtain, ring or arena.
- **Faces:** they match the sheets; no cartoon eyes on the leads or the side characters.
- **Look:** painterly throughout, not drifting to clean CG; light only from named sources; no glow or sparks.
- **Story beats:** each written beat happens, in order, roughly on time.

## 3 · Write it down (`templates/audit.md`)

`AUDIT_SCxx.md` has a beat table (landed, partly, no), a prop table (time, prop A, prop B, problem), the QA numbers, one
line of verdict and the fix for the next take, if any.

## Auto-fail (regenerate or fix in the edit before showing anyone)

- More or fewer than the right number of arms or hands, or a hand not joined to a sleeve.
- An extra prop, a prop in the wrong hand, a prop that changes design, or a blade pointing at or touching a body.
- A garment that turns into an arena, ring, tube, banner or curtain.
- A frozen span that is not a deliberate beat.
- Blood or a wound the user didn't ask for.
- Text, captions, watermarks or storyboard marks in the picture.

## Fix it in the edit first (free)

| Fault | Edit fix |
|---|---|
| A bad first second | set `offset` in film.json to start the clip later |
| A glitch near the edge of the frame | push in with zoompan, eased (`zoompan=z='min(1.12,1+0.0006*on)':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1080x1920:fps=30`) |
| One good half in each of two takes | splice them on a cut or on a matching action |
| The clip is a little short | `fit: auto` retimes up to ~15%; beyond that, retake |
| Wrong pacing against a narration word | move the scene boundary a few frames (keep the windows contiguous) |

Only retake when the edit can't save it. Change one cause per retake and log it in the audit.
