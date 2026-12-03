# The locked reference images

The video model gets only these images in every scene: one clean sheet per character, one sheet of the hero prop and
one look sample. Make them once and reuse their IDs for the whole film, which keeps every scene the same film.

## What each one is for

| Image | Locks | Must not contain |
|---|---|---|
| Character sheet | face, hair, headwear, costume colours and cut | props worn on the body that the film must not show (sheathed weapons, bags, extra jewellery), sandals or shoes the film should not have, a pose you don't want copied |
| Hero prop sheet | the one design of the prop: shape, materials, details | hands gripping it (also refused by moderation once), more than one design |
| Look sample | painting technique, palette, world, costume feel, mood | a pose or action that is wrong for the film (e.g. hands holding the cloth up), the prop in the wrong hand, text |

## Making them (gpt-image on Renoise; ask before spending)

- **Character sheet:** 4K 1:1 (~39 credits). Front, three-quarter and back views, plus 3–4 expressions. Plain
  background. Bare hands with no props. The costume as the film needs it.
  - When a character already exists (a painted still, a Meshy model, a cast photo), use it as the reference image and
    ask for a "clean sheet of the same person".
- **Prop sheet:** the film's own prop (render it from the 3D model if there is one), or a 2K painting. Show the whole
  object from 2–3 angles, laid flat, with no hands.
- **Look sample:** a painting the user likes, or one made at 2K (~24 credits) of the main world with the leads in it.
  - It is used for its style, so it may show people.
  - Check it like a prompt: every visible pose, prop and hand will leak.
  - Repaint it when it shows something wrong. On Sigajang, 895667 showed both fists holding the cloth's top edge. It was
    repainted twice: first with the film's badik (680645), then with the badik in Daeng's right hand and his left hand
    empty (680947).

## Using them in scenes

- Send only the images a scene needs. Keep Sari's sheet out of the scenes she isn't in, and leave the prop out of a
  scene where it is never seen.
- When a scene only needs to look continuous with an approved scene, a **cropped frame from that approved scene** makes a
  good look reference. Crop out anything risky (on Sigajang, the knives).
- A world plate (an empty establishing frame) or a first frame is not needed with this method. Describe places in text.
  On Sigajang, both made takes worse: a plate's cloth turned into a banner, and the first frames were rejected.
- Record every image in `film.json` → `cast` with a short role, and send them in a fixed order. In each prompt's
  REFERENCES section, give every image its job in words.
