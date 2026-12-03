# Keyframes and pose plates (optional, for approval stills only)

Keyframes are not inputs to the video model. Measured on Scene 15, they made MAGI-2 animate a slideshow (about 34% of the
source's motion). Use them only when the user wants approval stills, a storyboard, a thumbnail or tutorial pictures.

## When two bodies touch, pose them in 3D first
Image models paint hands well but don't reason about which arm a hand belongs to. Grabs, blocks and grapples failed
three prompt-only rounds. What worked:

1. **Reference analysis (written).** Camera angle, lens and how much of the frame the subject fills; who stands where;
   what the moment is about; the light direction.
2. **Limb map.** One line per hand: whose hand, which side, what it holds or touches, and where. A hand without a job
   gets one. Never leave a free fist.
3. **Pose plate.** Two grey mannequins on a Rigify human skeleton with IK arms and legs, the prop parented to the right
   hand and aimed along the blade, and the camera matched to the source frame. For a grab, set the hand target on the
   other man's wrist (one way only, so there is no dependency cycle). The Sigajang version is
   `Roblox/sigajang/magi_remake/pose_plate.py` (it needs the project's `human_previs/mannequin.py`).
4. **Check the plate.**
   - Elbows 30–165° and knees 90–175°. 180° means the target is out of reach.
   - Every hand is on its job.
   - Each blade tip is at least a hand's width clear of the other body.
5. **Restyle prompt, in this order:**
   1. the plate gives the bodies (copy exactly, add no limb);
   2. the source frame gives the set and framing;
   3. the cast sheets give faces and costume;
   4. the look sample gives the style;
   5. the limb map, spelled out;
   6. the counts;
   7. what to avoid.
6. **Compare loop (at most 3).** Put the result beside the plate and fix only the gaps, in this order: limb count, hand
   jobs, blade direction and count, camera, faces, look.

Paint any arrows or marks out of panels before using them anywhere near a video model.
