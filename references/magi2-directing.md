# Directing MAGI-2 with text

Every rule here cost at least one take on *Sigajang Laleng Lipa* or its Scene 15 tests. The measured numbers come from
`qa_take.py` ("pose change": the change in the action area over half a second, as a percentage of the Roblox source).

## Contents
1. What the model does with its inputs
2. Prompt structure
3. Writing motion that stays alive
4. Shots, cuts and timing
5. People: personality, crowds, extras
6. Light, look and sound
7. Words to avoid
8. Results that shaped these rules

## 1 · What the model does with its inputs

- **Images outrank text.** Whatever is visible in a reference image tends to appear in the clip, even when the text
  forbids it. Some examples:
  - Sheathed knives on a cast sheet appeared as extra handles at the waist.
  - A look sample with the cloth held up became a banner held up in every scene.
  - Storyboard arrows on panels were painted into the video.

  So the cure is in the image, not in more words. See `locked-refs.md`.
- **Still images make still video.** Eight keyframes as references gave 34% of the source's motion, with 4 of 9 shots
  held: a slideshow. Two cast sheets plus a world image and a sectioned text prompt gave 93% (take T). Clean cast sheets,
  the prop sheet, a look sample and an elevated prompt gave **103%** (v5, the approved fight).
- **@mentions are stripped to plain text.** `@task:678281` reaches the model as text, so the reference's job has to be
  in the words on the same line: "RAKA — @task:678281: his face, messy black hair, short black songkok with a gold band,
  black jas tutup with gold buttons."
- **The look sample sets style, world and costume, not the shots.** Say so: "The shots, poses and camera moves come from
  this text, not from this image."
- **Sound is always generated.** Describe it, because it affects the mood of the take, but the finished film uses the
  source's soundtrack.

## 2 · Prompt structure (templates/magi_prompt.md)

```
TITLE · scene · version          one line, then length and ratio
Role + intent                    "Act as an award-winning film director, ... Make <the moment>. Film it as if real
                                 performers ... Believable, tense, physical, culturally grounded. Not a spectacle.
                                 A moving oil painting, alive in every frame."
1. REFERENCES                    one line per image, with its job in words; say that there are only N images and that
                                 everything else comes from the text
2. THE WORLD (AND THE RITUAL)    place, time, light, the people who watch and why; then the garments and props, with physics
3. SHOTS                         "follow this order and timing": a time range, a title, the camera, then the action as
                                 wind-up → move → reaction → recovery
4. MOVEMENT AND LOOK             body mechanics, contact rules, the painting look, NOT-list (glossy CG, cartoon eyes, game arena)
5. RULES                         prop counts and hands, no blood/wounds/sparks/extra hands/text, sound, no speech, no music
```

Keep it about 6–9 k characters. Longer prompts did not do better; the wording mattered more than the length.

## 3 · Writing motion that stays alive

- **Every burst has four parts:** a wind-up (weight drops to the back foot, the arm draws back past the hip), the move,
  the other body's reaction, and a recovery. Write all four, or the model jumps between poses.
- **Breath and cloth fill a quiet moment.** In a quiet stretch, say what still moves: shoulders rise and fall out of
  rhythm, the wind lifts a hem, the knuckles whiten and ease, a bead of sweat runs. Never leave a span with nothing moving.
- **Physics is a cause.** Describe the cause, not only the result: "Raka cannot step away because the cloth holds his
  hips, so he twists his whole torso and bends sideways."
- **Contact is described by body part and side,** for example "Raka's open left hand clamps Daeng's right forearm below
  the wrist". Then say where the blade points: "the blade still in Daeng's fist, pointing away from both".
- **Near misses get a distance:** "the blade passes a forearm's length from his ribs, through empty air".
- **Real bodies, never acrobatics:**
  - weight lives in the heels and the balls of the feet;
  - the hips lead the shoulders;
  - knees stay bent;
  - no jumps, spins or kicks unless the source has them.
- **Control changes hands.** A fight where the advantage passes back and forth three times reads as choreography. One
  where both men simply swing reads as noise.

## 4 · Shots, cuts and timing

- **Four long shots beat eight short ones.** MAGI holds one pose per shot, so many short shots give many held poses.
  Merge source shots under ~1 s into their neighbours, and use camera moves instead of cuts.
- **Write the times as ranges that cover the whole clip**, for example "0.0–5.1 s — TITLE (camera)". The lint warns
  when the timeline ends early: the model fills the gap by holding.
- **Make the clip as long as the scene,** rounded up to whole seconds, 4–30 s. Trim in assembly.
- **Hook (the first 2–4 s of the film):** generate it as its own short clip so the opening composition and motion land
  exactly. It can be built on one reference image of the opening composition, already moving, in one unbroken camera
  move. End it in the same state as the next shot's start, so the cut reads as close-to-wide on the same action.
- **Transitions:** a match cut on a gesture ("the outward sweep of his pinned arm becomes the upward sweep of a kite
  string") works far better than "a wipe".
- **Camera grammar:** each shot says its size, angle and move. Instead of a rotating overhead, write "a high crane angle
  about 60° down, steady with a slight drift; no spinning, no rotating background". A rotating overhead turned a worn
  garment into a cloth arena.

## 5 · People: personality, crowds, extras

- **Give each lead a body-language personality.** For example: "Raka is contained, breathes slowly through his nose; his
  stillness is effort, not calm. Daeng is hotter, breath short and audible, jaw working." The two then move differently
  without more instructions.
- **Background people need their own actions,** with reasons: elders sitting cross-legged with hands on their knees, an
  elder closing his eyes, villagers leaning forward, a man holding a woman back. A crowd with nothing to do stands frozen.
- **Recurring characters need their own reference image.** Without one, a side character (Sari, the drummer) turned
  cartoonish.
- **Children are described with natural child proportions** and their own small costumes. Adults are described as
  "adult realistic proportions".

## 6 · Light, look and sound

- **Name two light sources with direction and colour,** for example "warm, unsteady orange torches low and to the side;
  cool silver moon above and behind, rimming shoulders and headcloths". Add dust in the light and sweat catching both.
- **Keep light words away from blades.** "The blade gleams" gave glowing trails. Write "steel is steel: it catches
  torchlight and moonlight, nothing more" or say nothing about light on it.
- **Describe the look as a technique:** "thick directional oil-paint brushstrokes on sky, cloth and sand; textured skin;
  deep shadows". Add a NOT list: "NOT glossy CG, NOT cartoon eyes, NOT a game-style arena".
- **Sound:** list the real sounds (wind, torches cracking, sand under heels, breathing, a shout, the hiss of a thrust).
  End with "No speech, no music", because the film's own voice-over and score go on top.

## 7 · Words to avoid (magi_batch.py lint warns on these)

| Avoid | Because | Write instead |
|---|---|---|
| freeze, frozen, hold still, pause, motionless | the model holds the frame | "neither moves their feet; only breath and cloth move" |
| glint, gleam, glow, flash, sparkle near a blade | light trails, sparks | "the steel turns toward the lens" |
| tube, ring, arena, circle (for a worn garment) | a set piece instead of a garment | "wrapped and knotted at their waists, hanging to the shins" |
| lock (for a clinch) | sometimes becomes a hold | "they strain chest to chest, forearms trapped low" |
| a wipe / a transition | a cheap effect | a match cut on a gesture |

Negated mentions ("NOT a ring, an arena") are fine and useful. Put them in the rules, not in the shots.

## 8 · Results that shaped these rules (Scene 15, 10 s fight)

| Take | Inputs | Pose change | Verdict |
|---|---|---|---|
| keyframes (652804) | blurred source video + 8 keyframes + 2 cast | ~34% motion | slideshow |
| storyboard (652394) | 8 panels + 2 cast | dead at 6–9 s | arrows leaked; a third badik appeared in the spin |
| T (677856) | 2 cast + 1 world + sectioned text | 64%, 3 frozen | alive, but the look drifted to clean 3D; extra hilts at the waist |
| v3 (677995) | 4 cast + world + 4 long shots, personalities, a living village | 79%, 0 frozen | alive; the cloth was held like a curtain; game-like slash trail |
| **v5 (678316)** | clean cast sheets + prop sheet + look sample + elevated choreography | **103%, 0 frozen** | **approved** |
| v6 | v5 with more fixes | — | the user preferred v5: keep the approved take and set the rest aside |
