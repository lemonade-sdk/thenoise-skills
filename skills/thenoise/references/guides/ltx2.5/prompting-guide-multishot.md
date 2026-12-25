<!-- source: https://ltx.io/blog/multi-shot-prompting | origin: official | fetched: 2026-12-23 | LTX team blog snapshot: the LTX-2.5 prompt guide (multi-shot, identity/audio carry) -->

# Multi-Shot Prompting Guide for LTX-2.5 | LTX Blog
URL: https://ltx.io/blog/multi-shot-prompting
Published: 2026-10-31
Author: LTX Team

Multi-Shot Prompting Guide for LTX-2.5 | LTX Blog

# Multi-Shot Prompting Guide for LTX-2.5

Multi-shot prompting for LTX-2.5: name each cut in prose, re-establish framing, carry identity and audio across cuts, and keep 2–4 shots per generation.

LTX Team

/ October 31, 2026

Key Takeaways

- Name every cut in prose and re-establish framing after it
- Carry identity and audio across cuts; keep 2–4 shots per clip
- Copy-paste multi-shot prompts plus when to stay single-shot

Multi-shot prompting in LTX-2.5 means describing several distinct shots, joined by explicit cuts, inside one prompt, so a single generation returns a short edited sequence instead of one continuous take. The rule that matters most: write the whole scene as one chronological paragraph and name every cut in plain language ("a hard cut transitions to a close-up of..."). Shot lists, numbered beats, and bare screenplay sluglines underperform. This guide is about video prompts, not the few-shot technique used with text LLMs.

Prerequisites: Multi-shot prompts work the same through the LTX API (`ltx-2-5-fast` or `ltx-2-5-pro`, no local GPU) and the open weights. Running LTX-2.5 locally takes an NVIDIA GPU with 32GB+ VRAM (A100 80GB or H100 recommended) and CUDA 12.7 or higher per the LTX system requirements; the LTX trainer docs recommend CUDA 13+ for best fine-tuning performance.

## Single-shot vs multi-shot prompts

Single-shot prompts describe one camera take; multi-shot prompts describe an edit. According to the LTX prompting guide, the two differ on four axes:

• Camera: single-shot is one continuous take. Multi-shot gets new framing after each cut.

• Transitions: single-shot relies on camera moves (pan, push-in). Multi-shot names the edit: hard cut, match cut, dissolve.

• Continuity: single-shot keeps one space and one set of subjects. Multi-shot re-identifies subjects when they reappear and says what carries across the cut.

• Audio: single-shot has one soundscape. Multi-shot states, at every cut, whether music, dialogue, or ambience continues or changes.

LTX-2.5 holds character, scene, lighting, visual style, and voice consistent across cuts in a native multi-shot generation. In multi-shot prompting, your job is to tell it where the cuts fall and what each new shot shows.

## What goes into every cut?

Every cut in an LTX-2.5 multi-shot prompt needs four pieces of information. Skip one and the model has to guess, which is where continuity breaks.

### Name the transition in prose

Transitions belong in a full sentence, not a tag. Phrases the docs use: "A hard cut transitions to...", "The view cuts to a close-up of...", "A match cut connects...", "The image dissolves into...". A match cut prompt should also state what the two shots share (a circular shape, a gesture, a color), because that shared element is what makes a match cut transition read as one.

### Re-establish the new framing

Framing resets at every cut. Restate shot scale, camera angle, who or what is in frame, and lighting if it changed. "A low-angle shot of the courier's boots on the wet curb" gives the model a complete new shot; "then his boots" does not.

### Carry identity across the cut

Identity holds when you reuse the same visual identifiers for recurring people and objects. Write "the woman in the red coat, earlier at the table, now..." rather than "she". Pick two or three identifiers per character (garment, hair, one prop) and repeat them verbatim after every cut.

### State what the audio does

Audio continuity is a separate decision from picture continuity. Say "the piano score continues across the cut" or "the dialogue drops; only wind remains." Leaving it out invites an abrupt, unmotivated change in the soundtrack.

## How many shots fit in one clip?

Shot count works best at 2–4 per LTX-2.5 generation, per the prompting guide; more cuts need clearer, shorter beats per shot. Give each shot one job, such as establish, detail, reaction, or wide, medium, close-up. Mark time explicitly with "Initially...", "A moment later...", "Simultaneously...".

Clip length sets the real shot budget. On the API, `ltx-2-5-fast` runs 6–20 seconds at 720p and 1080p (24 or 25 fps), while `ltx-2-5-pro` and every 1440p or 4K request cap at 10 seconds, according to the LTX-2.5 model page. Based on those limits, a working rule: four shots in a 10-second clip leaves about 2.5 seconds each, which suits reactions and inserts but not dialogue. For a four-shot scene with a spoken line, request 16–20 seconds on `ltx-2-5-fast` or drop to three shots.

Open-weights users set length in frames, and the video VAE requires `(F-1) % 8 == 0`. At 24 fps, 121 frames gives 5.04 seconds and 241 frames gives 10.04 seconds; 240 frames is invalid.

## Three multi-shot prompt examples

Multi-shot prompting examples below are cinematic AI video prompts that follow the documented structure: one paragraph, present tense, named cuts, repeated identifiers, and an audio state at each cut.

Two shots (establish, detail):

`A wide shot frames a small ceramics studio at dawn, pale blue light through a frosted window, shelves of unglazed bowls along the back wall. A potter in a green apron and rolled grey sleeves centers wet clay on a spinning wheel, the hum of the wheel and soft rain on the roof filling the room. A hard cut transitions to an overhead close-up of the clay as her thumbs open the center, water beading on the surface; the rain and wheel hum continue across the cut.`

Three shots with dialogue (wide, medium close-up, reaction):

`A wide shot shows a night ferry deck, orange deck lamps swaying, black water and distant harbor lights behind. A tall man in a navy peacoat and grey scarf leans on the rail beside a younger woman in a yellow beanie. Engine drone and wind fill the air. The view cuts to a medium close-up of the man in the navy peacoat, lamp light on one side of his face; he says quietly, "We should have told them." The engine drone continues under his voice. A hard cut jumps to a close-up of the woman in the yellow beanie, eyes lowering as she pulls her collar up; the wind rises and the dialogue stops.`

Four shots (montage, no dialogue):

`A wide shot opens on a desert highway at noon, heat shimmer over the asphalt, a red vintage convertible approaching from the horizon. A low drumbeat starts. The view cuts to a side tracking shot of the red convertible passing a row of faded billboards. A match cut connects the spinning front wheel to a spinning ceiling fan in a roadside diner, slow and identical in rhythm; the drumbeat continues across the cut. The image dissolves into a close-up of the driver, a woman with silver aviator sunglasses and a white headscarf, sliding into a booth as the drumbeat fades to diner chatter.`

## Why do shot lists underperform?

Shot lists are a formatting habit the model doesn't read the way an editor does. The LTX prompting guide says not to use a shot list, numbered beats, or screenplay sluglines unless you also describe the cut in prose, and notes that shot-list formatting written for other video models tends to underperform when pasted into LTX unchanged.

Before:

`SHOT 1: WIDE. Kitchen, morning.SHOT 2: CU. Coffee pours.SHOT 3: MCU. Man smiles.`

After:

`A wide shot frames a bright kitchen in morning sunlight, a man in a grey hoodie standing at the counter as a kettle clicks off. The view cuts to a close-up of dark coffee pouring into a white mug, steam rising; the kitchen ambience continues. A hard cut transitions to a medium close-up of the man in the grey hoodie as he takes a first sip and smiles, birdsong faint outside.`

The rewrite carries the same three shots but adds what each cut needs: the transition, the new framing, the repeated identifier, and the audio state. That habit is most of what multi-shot prompting asks of you.

## When should you stay single-shot?

Single-shot is the better choice for unbroken camera motion, intimate performance, or dialogue that must stay lip-synced in one framing, per the docs. For image-to-video from a first frame, the guide also recommends a single continuous take unless you deliberately describe a cut away from the opening image.

A practical inference from that guidance: keep each spoken line inside one shot. In the ferry example, the line sits entirely in the medium close-up, and the cut lands after it ends. If you cut mid-sentence, expect the sync to suffer. Multi-shot prompting still fits dialogue scenes; it needs the cut placed between lines.

## Prompt enhancer and auto duration

Prompt enhancement in LTX-2.5 is an optional rewrite pass by Gemma 4 E2B, enabled with `--enhance-prompt` in `ltx-pipelines` or a node in the official ComfyUI templates. The docs say not to use it for direct API requests. It helps most with short or rough prompts and adds latency. Since cuts and identity are editorial calls in multi-shot prompting, read the enhanced text and confirm every cut is still named and every identifier still matches. The LTX-2.5 prompt enhancer guide covers the rest.

Automatic duration (`"duration": null` on the API) sizes the clip to your prompt, and the docs note that a multi-shot sequence runs longer than a one-line action. It won't add a pause you didn't write, so write beats like "a beat of silence" into the shot that needs them. On prepaid accounts, credits are held against the longest duration your resolution and frame rate allow (up to 20 seconds on `ltx-2-5-fast` at 720p or 1080p and 24 or 25 fps, 10 on `ltx-2-5-pro`) until the job completes.

## Common multi-shot mistakes

Multi-shot prompting mistakes usually trace back to one missing cut element:

• Pronouns after a cut. "She turns" after a cut forces the model to guess who. Repeat the identifier.

• Silent audio decisions. No audio state at the cut produces arbitrary soundtrack changes.

• Too many cuts. Five or more shots in 10 seconds tends to leave each shot too short to register. Merge shots or raise duration.

• Geography drift. A character on the left in shot one appearing on the right with a new jacket in shot two reads as an error unless you say the cut jumps time or place.

• Mixed light logic. The guide asks for one coherent light logic per shot. State it again after any cut where the lighting changes.

## Summary

Multi-shot prompting in LTX-2.5 works when the full scene is one chronological paragraph and every cut is named in prose. Each cut needs four things: the transition, the new framing, repeated identifiers for recurring subjects, and an explicit audio state. Two to four shots per generation is the documented sweet spot; the clip's duration limit decides how much time each shot gets. Stay single-shot for lip-synced dialogue in one framing and for image-to-video from a fixed first frame.

Ready to try it? Take one of the three prompts above, swap in your own subjects while keeping the cut sentences, and generate it with LTX-2.5. For the single-shot fundamentals behind each shot, see the LTX-2.5 prompt guide.

LTX Team
