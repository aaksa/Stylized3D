# Example: *Sigajang Laleng Lipa*, a Roblox film remade as a moving oil painting

**The source.** A 108.3 s vertical Roblox film in Indonesian, with 52 shots. It tells the story of two Bugis friends who
fight a Sigajang Laleng Lipa duel, the duel fought inside one sarong. It has a voice-over, music, effects and
word-by-word captions.

**The result.** Eleven MAGI-2 clips, one per scene (the opening scene is split into a 4 s hook and the rest), laid over
the original soundtrack and captions. The film was assembled with `scripts/assemble_film.py film.json` (this
`film.json`; its paths are relative to the run folder `Roblox/sigajang/pipeline/runs/film_full/` in the author's
projects, so they will not resolve from here).

## The locked references (the only images any scene got)

| Name | ID | Job |
|---|---|---|
| Raka | task:678281 | clean cast sheet, black songkok and jas tutup |
| Daeng | task:678282 | clean cast sheet, red passapu and jas tutup |
| Sari | material:904632 | her sheet, only in her scenes |
| Badik | material:904633 | the film's knife, one design |
| Look | material:895667 → task:680947 | the painting; repainted so the knife is in the right hand and the left hand is empty |
| Drummer | task:652664 | only in the fight |
| SC01 crop | material:908448 | the look reference for SC05 (the knives cropped out) |

## The files, in the order they were made

1. `SCENES.md`: the scene plan, with the windows, the narration, what each scene shows, the light, the credits, the input
   rule and the sarong rule.
2. `SC01_source_as_text.md`: one Roblox scene written as shot-by-shot text (step 2).
3. `SC01_ELEVATED.md` and `SC07_ELEVATED.md`: the elevated scene descriptions (step 4).
4. `prompt_SC01_v4.md`: that text compressed into the MAGI prompt (step 5).
5. `prompt_SC06_fight_v5.md`: the fight prompt the user approved (103% of the source's pose change, nothing frozen).
6. `AUDIT_SC01_v1.md` and `AUDIT_SC06_fight_v5.md`: what the audits look like (step 7).
7. `film.json`: every scene, its window, take, prompt and references (step 8).

## What the user corrected along the way, now part of the method

- "Not smooth and alive": move from keyframes to storyboards to text-first.
- "Not good" (first frames) and the world plates: replaced by text-based places.
- "Use the attached Sari"; "prefer v5, revert": keep the approved takes and set the rest aside.
- The sarong: real woven silk, wrapped and knotted, never a tube, ring or arena. This became a rule in every scene.
- The badik: the same design in every shot, in right hands, contact only with empty left hands on forearms.
