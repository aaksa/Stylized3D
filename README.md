# Stylized3D

An agent skill (Claude Code, or any agent that reads `SKILL.md`). It turns a blocky or rough animation, such as a Roblox
film, a voxel scene or a previs, into a stylized-3D film of believable people. The film keeps the source's story, shot
order, timing, voice-over, music and captions.

The method is **text-first**. The video model (MAGI-2 on Renoise) gets only these images:
- one clean sheet per character;
- the hero prop;
- one look sample.

Everything else is text. Each source scene is written as shot-by-shot text, then raised into an "elevated" scene
description: real bodies, real cloth, a real culture and real light. That description is compressed into a sectioned
prompt. Every take is measured against the source and audited frame by frame, and the film is assembled over its
original soundtrack.

It was proven on a 108-second Roblox film remade as a moving oil painting. The approved fight reached 103% of the
source's motion with no frozen moment. With keyframes as references, the motion had been 34%. See
`examples/sigajang/`.

```
source.mp4 → analyse → source as text → locked refs → elevate → MAGI prompt → generate → QA → assemble
```

## Install

```bash
git clone https://github.com/aaksa/Stylized3D.git
```

```bash
bash Stylized3D/install.sh
```

`install.sh` checks for ffmpeg, Python 3.11+ with numpy, and the Renoise MCP server, then links the folder to
`~/.claude/skills/stylized3d`.

## Use

Ask for it in plain words, for example:
- "remake my Roblox film as a painterly AI film";
- "turn these scenes into text and build them with MAGI";
- "the AI fight looks frozen, make it alive".

`SKILL.md` has the whole workflow, and `references/` holds the directing rules.

## Scripts (`python3.11 -I scripts/<name>.py -h`)

| Script | Does |
|---|---|
| `analyze_source.py` | cuts, motion and key frames of the source → `shots.json`, `contact.jpg` |
| `scene_windows.py` | shots + caption words → one window per story scene |
| `contact_sheet.py` | timestamped frame sheets: a source scene to write as text, or a take to audit |
| `magi_batch.py` | lints prompts; builds the Renoise `create_tasks` batch from `film.json` |
| `qa_take.py` | measures a take against its source window: pose change, frozen spans, held shots, cuts |
| `assemble_scene.py` | one scene in context, with the film's audio, captions and logo |
| `assemble_film.py` | the whole film from `film.json`; a scene with no take becomes a placeholder |

Generating clips spends Renoise credits. The skill always shows the cost and waits for your OK.

## License

MIT
