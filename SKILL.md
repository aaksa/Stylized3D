---
name: stylized3d
description: Remake a blocky or rough animation (a Roblox film, a voxel scene, a CozyClay or Blender previs) as a stylized-3D film of believable people, such as a moving oil painting. The intended source is a finished 3D film made in Meshy (Meshy Agent), where the cast, props, sets and all the cinematography (shots, camera, staging, timing) are already decided; this skill transfers that film to text and MAGI rebuilds it in a new style. The story, shot order, timing, voice-over and captions stay. It is text-first. MAGI-2 on Renoise gets only character sheets, the hero prop and one look sample. Each source scene is written as shot-by-shot text, raised into an elevated, culturally and physically true scene description, then turned into a sectioned prompt. Each take is checked against the source (motion, frozen spans, props frame by frame), and the film is assembled over its own soundtrack. Use it whenever the user wants to remake, restyle, "recreate with AI" or make cinematic a Roblox or previs animation with MAGI or another AI video model, mentions cast sheets plus a look sample, scenes as text, elevated scene descriptions or "build all the scenes", or needs AI fight scenes that stop looking frozen or keep a weapon or garment consistent.
---

# Stylized3D: a blocky animation into a stylized-3D film, text-first

The source animation already holds the film: the story, the shot order, the timing to the narration and the sound. The AI's
job is only to replace the blocky picture with believable people in a chosen look. This skill keeps everything that works
in the source and gives the video model as little to copy as possible.

**This method won after other methods failed.** It was proven on *Sigajang Laleng Lipa*, a 108 s, 52-shot Roblox film
remade as a moving oil painting in 11 MAGI-2 clips (`examples/sigajang/`). These approaches were tried and lost:
- **Keyframes as references:** they gave about 34% of the source's motion, so the film played like a slideshow.
- **Storyboard panels:** the panel arrows leaked into the video.
- **First frames:** the user rejected them as "not good".
- **World plates:** the cloth in the plate was copied as a banner.

Images lock *who* and *what it looks like*. The text carries *what happens*.

**The film is made in Meshy first.** The intended input is a complete 3D film made with Meshy (Meshy Agent): the cast,
the props, the sets and all the cinematography (shots, framing, camera moves, blocking, light, cuts), timed to its
voice-over and music. Once that film is finished, this skill transfers it to text and MAGI repaints it. Nothing is
re-decided after the Meshy film: if a shot, a camera move or a piece of timing should change, change it in Meshy and
re-export, then re-run the scenes it touches.

## The pipeline

```
0 MESHY FILM ─► source.mp4 ─► 1 ANALYSE ─► 2 SOURCE AS TEXT ─► 3 LOCKED REFS ─► 4 ELEVATE ─► 5 PROMPT ─► 6 GENERATE ─► 7 QA ─► 8 ASSEMBLE
                            shots.json   source/SCxx.md      cast + prop +    SCxx_       prompt_    take_*.mp4    qa_*.json   film.mp4
                            windows.json                     look sample      ELEVATED.md SCxx_v1.md               audit sheet
```

One run folder per film, with a `film.json` (copy `templates/film.json`) holding the source, the soundtrack, the captions,
the cast refs and one entry per scene: its window, its prompt, its refs and its chosen take. Every script reads it, so a
retake is one line changed and one command re-run. All scripts are in `scripts/` and run as `python3.11 -I scripts/X.py`.
They need ffmpeg and a Python 3.9+ with numpy (`install.sh` says which one).

### 0 · Make the film in Meshy (before this skill)
If the user has no finished film yet, help them make one in Meshy first:
- **Cast, props and sets** with Meshy Agent: one model per character (rigged and animated), the hero prop, the places.
- **All the cinematography in 3D:** each shot's framing and lens, the camera moves, where every character stands and
  moves, the light and the cuts.
- **Timing:** every action on its word of the voice-over and its beat of the music; captions from the voice-over.
- **Export** the finished film (`source.mp4`) with its soundtrack and caption word timings. This is the director's cut
  that every later step follows.

### 1 · Analyse the source
- `analyze_source.py SOURCE.mp4 RUN/` → `shots.json` (cuts, motion, key frames) and `contact.jpg`.
- `scene_windows.py RUN/shots.json RUN/scene_windows.json --scene SC01 0 13.033 ... --words caption_words.json`
  groups the shots into story scenes, with each scene's narration.
  - Put scene boundaries on story beats near a source cut, never inside a spoken word. The script flags both problems.
  - Each scene becomes one AI clip as long as its window. A scene over ~20 s, or one whose opening seconds must land
    exactly (the hook), can be split in two (SC01a/SC01b in the example).

### 2 · Write the source as text
For each scene:
1. Make a frame sheet: `contact_sheet.py SOURCE.mp4 RUN/SCxx/source_sheet.jpg --t0 T0 --t1 T1 --fps 2`.
2. Write `RUN/source/SCxx.md` from `templates/source_scene.md`. For each shot, give the time, camera, who is where,
   what each hand does, the light, the cut, and finally what the scene *says*.

This text is now the reference, not the video. Read the source's game shorthand as what it stands for. A Roblox "tube of
cloth" is a real sarong wrapped round two men, and a block-arm swing is a real knife thrust with a wind-up. Ask the user
when you aren't sure what a game element stands for.

### 3 · Lock the reference images (only these, made once)
- **One clean cast sheet per character:** face, headwear, costume.
- **The hero prop:** one design, used in every scene.
- **One look sample:** the painting style, the world and the mood.

Generating them costs credits (gpt-image 2K ≈ 24, 4K 1:1 sheet ≈ 39), so ask first. Images outrank text:
- **Strip from each cast sheet anything the film must not copy.** Sheathed knives on the sheets became extra handles at
  every waist.
- **Check the look sample for poses and props.** A sample with both men holding the cloth up produced a banner sarong
  until it was repainted with the knife in the right hand and the left hand empty.

Record each ID with its role in `film.json` → `cast`. Details: `references/locked-refs.md`.

### 4 · Elevate each scene
Write `RUN/SCxx/SCxx_ELEVATED.md` from `templates/elevated_scene.md`.
- **Keep:** the story, the order of events and the timing to each narration word.
- **Change:** how it is *played* — real bodies, real cloth, real culture, real light, the motivation behind every
  move, and background people with jobs of their own.

When the subject is a real tradition, research it and say what is authentic: the garment, how it is worn, who watches and
why. Then write the scene's rules: movement, props, contact, blood (none unless the user asks), look, sound and meaning.
`examples/sigajang/SC01_ELEVATED.md` is the bar to meet.

### 5 · Compress it into the MAGI prompt
Write `RUN/SCxx/prompt_SCxx_v1.md` from `templates/magi_prompt.md`. It has five sections:
1. References, each with its job in words.
2. The world and the ritual.
3. The timed shots.
4. Movement and look.
5. Rules.

Then run `magi_batch.py lint` on it. The rules that cost takes are in `references/magi2-directing.md`. Read it before
writing your first prompt. The short version:
- Fewer, longer shots.
- Every move is wind-up → move → reaction → recovery.
- Never write freeze, hold or pause.
- No light words near blades.
- Personalities in body language.
- Every reference's role spelled out, because @mentions become plain text.

### 6 · Generate (spends the user's credits)
1. Build the task list with `magi_batch.py batch RUN/film.json SC02 SC03 ... --out RUN/batchN.json`.
2. Price it with `mcp__renoise__estimate_cost` and get the balance with `get_account`.
3. Show the user the scenes, seconds, credits and balance, then **wait for their explicit OK in chat**. A tool approval
   is not consent.
4. Run `create_tasks`, then `wait_tasks` (6–15 min each), then `download_results` into `RUN/SCxx/take_SCxx_<task>.mp4`.

Run one take per scene by default and retake only what fails QA. A failed or refused task refunds its credits. If a take
is refused by moderation, tell the user what was refused. You may propose restaging the moment so it is different, with
their OK. Never reword the same content to slip past review. Details and costs: `references/renoise-magi2.md`.

### 7 · QA every take before anyone sees it
- `qa_take.py RUN/shots.json TAKE.mp4 --window T0 T1 --name SCxx_v1`
  - **Pose change:** a fight should be ≥ 80% of the source; a quiet scene can be 50–80%.
  - **Frozen half-seconds:** none, or each one explained.
  - **Cuts and held shots.**
- `contact_sheet.py TAKE.mp4 audit.jpg --fps 3 --crop ...`
  - Count the hero props, hands and garments frame by frame. Most extra blades appear inside a clinch.
- Write `RUN/SCxx/AUDIT_SCxx.md` from `templates/audit.md`. Fail the take on any auto-fail in `references/qa.md`.

Fix by changing one cause per retake, and log what changed. Small faults can be fixed in the edit, at no cost:
- start the clip later (`offset`);
- trim it;
- splice two takes on a cut;
- push in with zoompan to frame out a glitch.

### 8 · Assemble over the original soundtrack
- `assemble_scene.py RUN/film.json SCxx OUT.mp4 [--clip new_take.mp4]` shows one scene in context, with the voice-over,
  captions and logo. Use it to judge a take.
- `assemble_film.py RUN/film.json RUN/FILM_vN.mp4 [--preview]` builds the whole film:
  - every scene is fitted to its window (trimmed, or retimed when it is up to 15% short);
  - a scene without a take shows the source picture as a placeholder;
  - the film's own audio, captions and logo go on top.

MAGI's generated sound is dropped, so the film stays in sync with the narration that already exists. Keep every film
version (`_v1`, `_v2` …) so the user can compare.

## Working with the user
- **Show before you spend.** Send the elevated text or a cheap check (a frame sheet, a QA sheet) before a batch.
- **One scene first.** For a new film or a new look, run one scene first and get an OK before the batch.
- **Write their corrections into the rules.** Put each correction into the scene rules and into `film.json` →
  `lint_avoid`, so every later prompt carries it. On Sigajang:
  - "real woven silk, wrapped and knotted, never a tube or arena";
  - "same badik in every shot";
  - "prefer v5, revert".
- **Keep approved takes.** Never overwrite one. Set rejected work aside (`_set_aside/`) rather than deleting it.

## Files
- `scripts/`:
  - `analyze_source.py`
  - `scene_windows.py`
  - `contact_sheet.py`
  - `magi_batch.py` (lint and batch)
  - `qa_take.py`
  - `assemble_scene.py`
  - `assemble_film.py`
  - `s3d_common.py`
- `templates/`:
  - `film.json`
  - `source_scene.md`
  - `elevated_scene.md`
  - `magi_prompt.md`
  - `audit.md`
- `references/`:
  - `magi2-directing.md`: prompt rules and failure modes. **Read it before the first prompt.**
  - `locked-refs.md`: making cast sheets, prop and look sample.
  - `continuity.md`: props, weapons, garments, cloth physics, contact lanes.
  - `qa.md`: metrics, audit and auto-fail list.
  - `renoise-magi2.md`: MCP calls, limits, costs, moderation.
  - `keyframes-optional.md`: pose plates and keyframes for approval stills, not for the video model.
- `examples/sigajang/`: the proven run:
  - `film.json`
  - one source scene as text
  - its elevated description and prompt
  - an audit
  - the approved fight prompt
  - the measured results
