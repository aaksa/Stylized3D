# Stylized3D

**Remake a blocky animation as a stylized-3D film with believable people, while keeping its story, timing and soundtrack.**

Stylized3D is an agent skill for Claude Code, or any agent that reads `SKILL.md`. Its input is a rough animation, such
as a Roblox film, a voxel scene, a CozyClay previs or a Blender playblast. It rebuilds that animation scene by scene with
an AI video model (MAGI-2 on Renoise) in a chosen look, here a moving oil painting. The remake keeps the source's shot
order, its timing to the frame, its voice-over, its music and its captions.

The intended way to work: **make the whole film in [Meshy](https://www.meshy.ai) first**, then use Stylized3D to turn the
finished film into text and remake it with MAGI-2.

![Roblox source above, the Stylized3D remake below, at the same film time](docs/images/before_after.jpg)

*The example film is a 108-second Roblox story about the Bugis duel Sigajang Laleng Lipa. Each column shows the same
moment of the film. The voice-over and captions are the original ones; only the picture changed.*

---

## Start in Meshy: finish the film before any AI video model sees it

Every creative decision is made in 3D, where it is cheap to try and easy to change. With Meshy (Meshy Agent) you make:
- **the cast:** every character, modelled, rigged and animated;
- **the props and the sets:** the hero prop, the places, the crowd;
- **all the cinematography:** the shots, the framing, the camera moves, the blocking of every character, the light and
  the cuts;
- **the timing:** every action placed on the voice-over and the music.

When the Meshy film is complete (picture, voice-over, music and captions), it is the director's cut. Stylized3D then
transfers it to text, scene by scene and shot by shot, and MAGI-2 rebuilds the picture in a new style from that text.
Nothing is re-decided at that point: the story, the camera, the staging and the timing all come from the Meshy film.

```mermaid
flowchart LR
  M[Meshy<br/>cast, props, sets,<br/>camera, staging, timing] --> F[Finished 3D film<br/>+ VO, music, captions]
  F --> T[Stylized3D<br/>the film as text]
  T --> G[MAGI-2<br/>the same film,<br/>new style]
```

*The example film was made this way: a Roblox-style 3D film whose cast and props were made with Meshy Agent, finished
with its narration, then read scene by scene and remade as a moving oil painting.*

---

## The idea: images say *who*, text says *what happens*

AI video models copy what they are shown. If you feed in many still images of the scene (keyframes, storyboard panels,
first frames), the model tends to hold those images instead of animating between them. Measured on the fight scene,
keyframes as references gave only about **34%** of the source's motion. The result played like a slideshow.

So Stylized3D gives the model as few images as possible, and lets the text carry all the motion:

| The model gets | What it locks |
|---|---|
| One clean **cast sheet** per character | faces, hair, headwear, costumes |
| One sheet of the **hero prop** | the one design of the prop (here the badik knife) |
| One **look sample** | the painting style, the world and the mood |
| **Text** | everything else: places, light, shots, camera, choreography, timing |

![The only images the video model ever got](docs/images/locked_refs.jpg)

*These five images, and nothing else, were used for all eleven clips of the film. There are no first frames, world
plates or keyframes. The cast sheets show bare hands on purpose: in an earlier version the sheets showed sheathed knives,
and the model added extra handles at every waist.*

![Three ways of making the same 10-second fight](docs/images/method_comparison.jpg)

*The same fight made three ways, with stills taken at the same moments. The numbers are the take's motion as a
percentage of the Roblox source's, measured with `qa_take.py`.*
- **Keyframes:** the model held the images, at about 34% of the source's motion.
- **Text-first, first try (T):** the motion came alive at 64%, but the look drifted toward clean 3D, and the cast
  sheets' sheathed knives turned into extra hilts.
- **Text-first, elevated (v5):** clean sheets, the prop sheet, a look sample and choreography written like a film
  director's. It reached 103% of the source's motion with nothing frozen, and it was the approved take.

---

## How it works

```mermaid
flowchart LR
  M[0 Make the film in Meshy<br/>cast, props, camera, timing] --> A
  A[Finished 3D film<br/>+ soundtrack + captions] --> B[1 Analyse<br/>cuts, motion, scenes]
  B --> C[2 Source as text<br/>shot by shot]
  C --> E[4 Elevate<br/>real bodies, cloth, culture, light]
  R[3 Locked refs<br/>cast sheets, prop, look sample] --> F
  E --> F[5 MAGI prompt<br/>5 sections, linted]
  F --> G[6 Generate<br/>MAGI-2 on Renoise]
  G --> H[7 QA<br/>motion, frozen spans, prop audit]
  H -- retake one cause --> F
  H --> I[8 Assemble<br/>over the original soundtrack]
```

0. **Make the film in Meshy.** Build the cast, props and sets with Meshy Agent and direct the whole film in 3D:
   shots, camera, blocking, light and timing to the voice-over. Finish it with its soundtrack and captions. Everything
   after this step only transfers that film to text and repaints it.
1. **Analyse the source.** `analyze_source.py` finds every cut and measures motion. `scene_windows.py` groups the
   shots into story scenes, each with its exact window and the narration spoken over it. Each scene becomes one AI
   clip, exactly as long as its window.
2. **Write the source as text.** `contact_sheet.py` puts a frame every half second on one sheet. From it, each scene
   is written as shots: who is where, what each hand does, the camera, the light, the cut. Game shorthand is read as the
   real thing it stands for. In the example, a Roblox "tube of cloth" is a real sarong wrapped round two men.
3. **Lock the reference images.** Make the cast sheets, the prop sheet and the look sample once, and reuse them in
   every scene. Strip from them anything the film must not copy.
4. **Elevate each scene.** Keep the story, the order of events and the timing to each spoken word. Rewrite how it is
   played: real body mechanics, every move with a wind-up and a recovery, cloth with weight, background people with
   jobs of their own, and the culture done right.
5. **Compress it into a prompt.** Use five sections: references, world, timed shots, movement and look, rules.
   `magi_batch.py lint` warns about wording that has cost takes before. Words like "freeze" make the model hold a
   pose, and light words near a blade turn into glowing trails.
6. **Generate.** `magi_batch.py batch` builds the task list from `film.json`. The skill shows the credit cost and
   waits for your OK before spending anything.
7. **QA every take.** `qa_take.py` compares the take with its source window and flags frozen half-seconds and held
   shots. `contact_sheet.py` makes a frame-by-frame audit for counting props and hands. Small faults are fixed in the
   edit (a later start, a trim, a splice, a push-in); a retake changes only one cause.
8. **Assemble.** `assemble_film.py` fits every clip to its window, frame-exact, and lays the film's own soundtrack,
   captions and logo over it. A scene without a take shows the source picture, so the film is always complete and in
   sync.

![QA: source key frames above the remake at the same moments](docs/images/qa_fight.jpg)

*`qa_take.py` output for the fight. The top row is the Roblox source and the bottom row the AI take at the same
moments. The Roblox "tube" became a sarong wrapped and knotted at the waist. Sari is held back by a villager, and the
drummer opens the scene. Pose change: 96% of the source, with no frozen half-second.*

![Prop audit: a frame every third of a second](docs/images/prop_audit_fight.jpg)

*`contact_sheet.py --fps 3 --crop …`: the prop audit. Each tile is checked: exactly one badik per man, in the right
hand, the same design, visible, with no duplicate. Extra blades tend to appear inside clinches and fast turns, so
those spans get a closer look.*

---

## Install

```bash
git clone https://github.com/aaksa/Stylized3D.git
```

```bash
bash Stylized3D/install.sh
```

`install.sh` looks for ffmpeg, a Python 3.9+ with numpy, and the Renoise MCP server (needed to generate clips). It then
links the folder to `~/.claude/skills/stylized3d`. Nothing is downloaded.

## Use

Ask in plain words, for example:
- "I finished my film in Meshy. Turn it into text and remake it with MAGI."
- "Remake my Roblox film as a painterly AI film."
- "Turn these scenes into text and build them with MAGI."
- "The AI fight looks frozen. Make it alive."

Start a project by copying `templates/film.json` into a run folder. It is the one file every script reads: the source,
the soundtrack, the captions, the cast references and, for each scene, its window, prompt, references and chosen take.

| Script (`python3.11 -I scripts/<name>.py -h`) | Does |
|---|---|
| `analyze_source.py` | cuts, motion and key frames of the source → `shots.json`, `contact.jpg` |
| `scene_windows.py` | shots + caption word timings → one window per story scene, with its narration |
| `contact_sheet.py` | timestamped frame sheets: a source scene to write as text, or a take to audit |
| `magi_batch.py` | lints prompts; builds the Renoise `create_tasks` batch from `film.json` |
| `qa_take.py` | a take against its source window: pose change, frozen spans, held shots, cuts |
| `assemble_scene.py` | one scene in context, with the film's audio, captions and logo |
| `assemble_film.py` | the whole film from `film.json`, frame-exact; a scene with no take becomes a placeholder |

## What's inside

```
SKILL.md                  the workflow the agent follows
references/               magi2-directing · locked-refs · continuity · qa · renoise-magi2 · keyframes-optional
templates/                film.json · source_scene · elevated_scene · magi_prompt · audit
scripts/                  the seven scripts above, plus their shared helpers
examples/sigajang/        the full worked example: scene plan, a scene as text, elevated scenes, prompts, audits, film.json
docs/images/              the pictures in this README
```

Generating clips spends Renoise credits (MAGI-2 costs about 11 credits a second). The skill never starts a generation
without your explicit OK.

## License

MIT
