# Method

## Edit mode beats from-scratch generation

Passing the weak frame as photo 1 and asking to edit it keeps the identity much better than describing the person and generating a new image. Extra reference photos go after it and are used for face shape only.

## Prompt recipe

- Say it is the same real person and must stay recognisable.
- Remove the webcam look explicitly (blur, compression).
- Plain blurred studio background in the episode palette, no text and no logos in the picture. Text is added later by Pillow, so it stays sharp and editable.
- Framing: whole head with air above, face slightly right of centre, left third calm for the headline.
- Per-person rules come from the profile.

## Lessons

- "Natural skin texture" ages the face: the model adds pores, fine lines and fatigue. Ask for even skin with natural texture and add "do not add wrinkles or age marks that are not in the source".
- A reference portrait that is itself generated will pull the result towards its flaws (for example a too round face). Use real photos as identity references.
- Hair colour and style come from the current frame only, never from older reference photos.
- Matte skin must be asked for, otherwise guests get forehead shine.
- Tune a profile in small rounds and compare side by side. Seven rounds settled one difficult profile; stop when the owner approves.

## Layout

- 16:9: text on the left, the face on the right, a scrim under the logo so a light outfit does not swallow it.
- 9:16: text and logo between y 270 and 1440 (Reels and Shorts overlays cover the rest). A tall gradient from the bottom keeps text readable.
- Headlines: no trailing period, no long dashes, lines of at most 28 characters.
