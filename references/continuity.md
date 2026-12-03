# Continuity: props, weapons, garments, contact

The video model doesn't track objects. It redraws them in every frame, so a prop can multiply, vanish, change hands or
change design. Everything here is written so that the model has no reason to redraw the object differently.

## The hero prop (a weapon in the example)

In the world section, state it as a rule for persistent objects:

> Each man holds exactly ONE badik, already drawn, in his RIGHT hand, from the first frame to the last: it never leaves
> his hand, never changes hands, never disappears, never duplicates, never changes design, never flies free. No sheaths
> and no second handle anywhere on their bodies.

- **The design in words, every time:** "grey damascus-patterned steel with one curved belly, a thin gold collar ring,
  a dark wooden pistol-grip handle". Plus the prop sheet as an image.
- **Weapon lanes.** Keep each prop in clear view against the sky or the ground, on the outside of the pair. Knife hands
  never meet between the chests, and are never hidden behind a body, a hand or the cloth.
- **Contact only by empty hands.** The men touch only with their empty LEFT hands, on the other man's right FOREARM below
  the wrist, so the fist, the hilt and the whole blade stay visible beyond the grip. Facing each other, a left hand is
  straight across from the other man's right hand, so no arm has to cross.
- **No blade on a body.** Misses pass a forearm's length away. In a clinch, the blades stay low beside each man's own
  hip, pointing down and out.
- **Where extra props appear.** Blades multiplied in clinches, fast spins and overhead shots. Count them in those spans
  first (`contact_sheet.py --fps 6` over the span). On Sigajang, a third handless blade at 2.5 s of the hook was framed
  out with a push-in in the edit rather than paid for again.
- **Where the prop must stay hidden** (sheathed, or before it is drawn), say exactly what shows: "only the dark wooden
  grip shows above the sash; no blade is seen".

## Garments and cloth (the sarong rule)

The user's correction, which applies to every scene: a garment is real fabric, filmed as in a live-action historical
film.

- **What it is:** "one single rectangular length of woven red-and-navy plaid silk, wrapped around BOTH men together and
  knotted and tucked at their waists, hanging to their shins."
- **How it behaves:** it has weight, gravity and friction:
  - deep vertical folds where it hangs loose;
  - creases where it is pulled;
  - frayed hems swinging round calves and feet;
  - slack folds between the hips when they lean together;
  - taut across both backs when one steps back;
  - diagonal wrinkles when they twist.
- **What it does to the action:** "the only boundary that restricts them: neither can step back more than a short pace".
- **What it is not:** "NOT a circular arena, a ring, a wall, a tunnel or a separate world; nobody holds it up with a hand;
  the yard around them is ordinary open ground".
- **Read game shorthand through this rule.** The Roblox source showed a rigid tube. The text describes the real garment.

The same approach works for any cloth, rope, cape or flag: say what it is, how it is attached, what it does under
gravity and under pull, and what it must never turn into.

## Characters

- **Screen direction:** who is on the left and who is on the right. Keep it the same across cuts unless the camera
  crosses on screen.
- **Colour coding:** "Raka in black with a black songkok with a gold band; Daeng in red with a tall red passapu. Each
  hand belongs to a sleeve of its man's colour."
- **Body changes carried through the story** (a wound, a binding, dirt, a torn sleeve) are written into every later
  scene that shows that character.

## Blood and harm

The default is none: no blood, no wound, no cut, no piercing. A story beat that needs harm is shown by its effect. On
Sigajang, a blade clips the back of Raka's hand, his badik drops, he clutches the hand to his chest, and a cloth binding
appears in a later scene. Ask the user before showing more. This also keeps takes from being refused by moderation.
