<!-- source: https://ltx.io/blog/lighting-prompt-guide | origin: official | fetched: 2026-12-23 | LTX team blog snapshot; lighting vocabulary for the LTX-2 family -->

# Lighting Prompt Guide For AI Video: Cinematic Lighting Prompts | LTX Blog
URL: https://ltx.io/blog/lighting-prompt-guide
Published: 2026-10-30
Author: LTX Team

Lighting Prompt Guide For AI Video: Cinematic Lighting Prompts | LTX Blog

# Lighting Prompt Guide For AI Video: Cinematic Lighting Prompts

Write cinematic lighting prompts for AI video with LTX-2.5: key, fill and rim light, high key and low key, golden hour, practicals and changing light.

LTX Team

/ October 30, 2026

Key Takeaways

- Name source, direction, quality and color in one or two literal lighting sentences.
- Prompt phrases for three-point, rim, high key, low key, chiaroscuro and golden hour light.
- Time lighting changes to a trigger, one per clip, and fix misses with Retake.

Lighting is the fastest way to change the mood of an LTX-2.5 shot without touching the subject or the camera. Write it as one or two literal sentences that name the light source, its direction, its quality and its color, place them after the subject, setting and camera, and describe any change in light in the order it happens. This guide turns standard cinematic lighting setups into lighting prompts for AI video that fit the documented LTX-2.5 prompt structure.

## How do you prompt lighting in AI video?

Lighting in an LTX-2.5 prompt belongs in plain, physical description, not a pile of style tags. The prompting guidance in the LTX open-source documentation asks for detailed, chronological descriptions written as a single flowing paragraph within 200 words, and lists "describe lighting and colors" as one of seven building blocks of a prompt.

### Source, direction, quality, color

Source, direction, quality and color are the four attributes that make a lighting sentence specific. Compare "moody lighting" with "Warm tungsten light from a desk lamp on the left falls across her face, leaving the right side in soft shadow." A tag like "cinematic lighting" says nothing about where light comes from, so the model has to guess. Name the shadow too: "deep shadow under the brim of his hat" gives the frame a contrast target.

### Where lighting sits in the prompt

Lighting placement follows the documented order: main action in one sentence, then movements and gestures, appearances, background and environment, camera angles and movements, lighting and colors, and finally changes or sudden events. Inside the 200-word budget, cut adjectives from the appearance description before you cut the light direction.

Prerequisites: running the open-source LTX-2.5 model locally takes an NVIDIA GPU with 32GB+ VRAM (A100 80GB or H100 recommended) and CUDA 12.7 or higher, per the LTX system requirements. The hosted LTX API is the lower-barrier option.

## Cinematic lighting setups to prompt

Cinematic lighting setups give you a gaffer's vocabulary. Each gets a one-line definition and a phrase for the lighting slot.

### Three-point lighting

Three-point lighting combines a key light (the main source), a fill light (softens the key's shadows) and a rim light (separates the subject from the background). Prompt all three by position and strength: "A soft key light from camera left, a dim fill from the right, and a thin rim light outlining his shoulders against the dark background."

### Rim lighting for separation

Rim lighting places the source behind the subject so a bright edge traces the silhouette, which is how you pull a dark-haired subject off a dark background: "backlit by a cold rim light that traces the edge of her hair and jacket."

### High key and low key lighting

High key lighting is bright and low-contrast, the look of product spots and clean interviews. Low key lighting keeps most of the frame dark with one dominant source, the look of thrillers and noir. Describe shadow density explicitly: "evenly lit white studio, almost no shadows" versus "a single overhead bulb, most of the room falls into darkness."

### Chiaroscuro and hard shadows

Chiaroscuro lighting is low key pushed to the extreme. Hard light needs a small or distant source in the description: "a hard shaft of light from a high window cuts a diagonal across the table, everything outside it falls to black."

## Which time of day should you prompt?

Time of day is a lighting decision: write a sun or sky position, not a single word.

### Golden hour lighting

Golden hour lighting is low, warm sun with long shadows. State where the sun sits relative to the camera, because front-lit and backlit golden hour read very differently: "the low sun sits behind the rider, long shadows stretch toward the camera, and dust in the air glows amber."

### Blue hour, overcast and night

Blue hour is cool ambient light after sunset. Overcast is soft, nearly shadowless daylight. Night is the one that most often goes wrong, because "at night" does not say what lights the scene. Name the motivating sources: "lit only by sodium streetlights and the blue glow of a shop sign across the road."

## Practical and motivated light

Practical lights are sources visible in the frame: lamps, neon, candles, fire, screens. Motivated light is light whose direction matches a visible or implied source. Introduce the practical in the environment sentence, then refer back to it in the lighting sentence, so both parts of the prompt agree on where light comes from.

Atmosphere makes light visible. Haze, smoke or dust turns a window into beams, the effect usually called volumetric lighting: "thin haze hangs in the warehouse, and the skylight throws three pale beams onto the concrete."

LTX-2.5 generates synchronized audio and video in a single model, so a practical can double as a sound cue. "The fluorescent tube flickers and buzzes" describes both light and sound, and the generated audio may follow it. Test it per shot.

## How do lighting changes work in video?

Lighting changes are where a video prompt differs from an image prompt. The documented structure ends with "note any changes or sudden events," so write the change at the point in the action where it happens and tie it to a trigger: "as she opens the door, warm hallway light spills across the dark kitchen floor." A change with no physical cause tends to read as flicker.

Keep to one lighting change per clip. LTX-2.5 frame counts must satisfy (F-1) % 8 == 0, for example 97 or 121 frames, and a 121-frame clip at 24 fps runs about 5.04 seconds.

If the change lands at the wrong moment, the RetakePipeline regenerates a specific time region of an existing video from a text prompt and preserves everything outside that window. The source video must use the 8k+1 frame format and a resolution in multiples of 32. For a planned shift between two lighting states, keyframe interpolation with the TI2VidTwoStagesPipeline takes keyframe images at chosen frame indices, so a daylight still and a dusk still can bracket the shot.

## Cinematic lighting prompts for LTX-2.5

Cinematic lighting prompts work when the lighting sentence is as specific as the action sentence. Two complete examples:

Low key interior: "A detective lowers a photograph onto a cluttered desk and leans back in his chair. He wears a loosened tie and a rumpled grey shirt. The office is small, with venetian blinds behind him. The camera holds a static medium shot at eye level. A single hard desk lamp lights him from below and to the left, the blinds throw striped shadows across the back wall, and the rest of the room falls into darkness. Rain taps against the window."

Light change on a trigger: "A boy sits on the floor of a dark bedroom, reading a comic by flashlight. Cold moonlight from the window lays a pale rectangle on the carpet beside him. The camera holds a slow push-in from the doorway. Halfway through the shot, the hallway door opens and warm yellow light floods across the floor and onto his face, and he squints toward it."

LTX-2.5 pipelines also support automatic prompt enhancement through an `enhance_prompt` parameter (the LTX-2.5 prompt enhancer post covers it). Enhancement changes your wording, so check that the enhanced prompt kept your light direction and color.

## Why does a lighting prompt fail?

Lighting prompts usually fail for one of five reasons:

• Style tags with no source: replace "moody, cinematic lighting" with a named source and position.

• Conflicting sources: golden hour sun plus overhead fluorescent with no reason for both. Pick one key source and motivate the rest.

• Too many changes: three light shifts in five seconds read as flicker. Keep one and give it a trigger.

• Fighting the input image: in image-to-video, the conditioning image already carries a lighting state, so a prompt describing different light asks the model to reconcile two signals. Match the image, or write the change as an event.

• Night with no motivation: name the moon, streetlights or practicals.

The common prompt mistakes guide covers structure beyond lighting, and the camera movement prompt guide covers the slot just before lighting.

## Summary

LTX-2.5 lighting prompts work best as one or two literal sentences that name a source, a direction, a quality and a color. The documented LTX prompt structure places lighting and colors after camera angles and movements, inside a single paragraph of 200 words or less. Cinematic lighting setups such as three-point, rim, high key, low key and golden hour translate directly into those sentences when you also describe the shadows. Lighting changes belong at the moment they happen in the chronology, tied to a physical trigger, with one change per clip and frame counts that satisfy (F-1) % 8 == 0.

Ready to light your next shot? Start from the LTX-2.5 model, paste one of the example prompts above, and change one lighting attribute per generation so you can see what each word does.

LTX Team
