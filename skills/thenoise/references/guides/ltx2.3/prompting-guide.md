<!-- source: https://ltx.io/blog/prompting-guide-for-ltx-2 | origin: official | fetched: 2026-12-23 | LTX team blog snapshot; legacy LTX-2 guide, applies to 2.3; the 2.5-specific guide is a separate LTX post -->

# Prompting Direct audio-to-motion mapping for LTX-2 | LTX Blog
URL: https://ltx.io/blog/prompting-guide-for-ltx-2
Published: 2025-12-11
Author: LTX Team

Prompting Direct audio-to-motion mapping for LTX-2 | LTX Blog

# Prompting Direct audio-to-motion mapping for LTX-2

Legacy LTX-2 prompting guide: prompt structure, dialogue, audio, style terms and FAQs, with sample prompts. LTX-2.5 is current; see the LTX-2.5 prompt guide.

LTX Team

/ December 11, 2025

Key Takeaways

- LTX-2 is a legacy model. LTX-2.5 is the current LTX model and LTX-2.3 is the previous, still-supported model. For LTX-2.5, see the LTX-2.5 prompt guide.
- Write an LTX-2 prompt as one flowing paragraph of 4 to 8 present-tense sentences covering shot, scene, action, characters, camera movement and audio.
- Put LTX-2 dialogue in quotation marks, name the language or accent if needed, show emotion through posture and facial expression rather than labels like "sad", and avoid readable text and chaotic motion.

A good LTX-2 prompt is one flowing paragraph of 4 to 8 present-tense sentences that covers the shot, scene, action, characters, camera movement and audio, with dialogue in quotation marks and emotion shown through posture and facial expression. LTX-2 generates synchronized audio and video, so describing sound and speech matters as much as describing the image.

LTX-2 is a legacy model. The current LTX model is LTX-2.5, and LTX-2.3 is the previous, still-supported model. For prompting LTX-2.5, including multi-shot prompts and the prompt enhancer, see the LTX-2.5 prompt guide. The guidance below is kept for teams still running LTX-2.

###### PROMPT: ‍ An action packed, cinematic shot of a monster truck driving fast towards the camera, the truck passes the cameras it pans left to follow the trucks reckless drive. dust and motion blur is around the truck, hand held feel to the camera as it tries to track its ride into the distance. the truck then drifts and turns around, then drives back towards the camera until seen in extreme close up.

###### PROMPT: A warm sunny backyard. The camera starts in a tight cinematic close-up of a woman and a man in their 30s, facing each other with serious expressions. The woman, emotional and dramatic, says softly, “That’s it... Dad’s lost it. And we’ve lost Dad.” The man exhales, slightly annoyed: “Stop being so dramatic, Jess.” A beat. He glances aside, then mutters defensively, “He’s just having fun.” The camera slowly pans right, revealing the grandfather in the garden wearing enormous butterfly wings, waving his arms in the air like he’s trying to take off. He shouts, “Wheeeew!” as he flaps his wings with full commitment. The woman covers her face, on the verge of tears. The tone is deadpan, absurd, and quietly tragic.

## What should an LTX-2 prompt include?

An LTX-2 prompt should include six key aspects: the shot, the scene, the action, the characters, the camera movement and the audio.

- Establish the shot. Use cinematography terms that match your preferred film genre. Include aspects like scale or specific category characteristics to further refine the style you’re looking for.
- Set the scene. Describe lighting conditions, color palette, surface textures, and atmosphere to shape the mood.
- Describe the action. Write the core action as a natural sequence, flowing from beginning to end.
- Define your character(s). Include age, hairstyle, clothing, and distinguishing details. Express emotions through physical cues.
- Identify camera movement(s). Specify when the view should shift and how. Including how subjects or objects appear after the camera motion gives the model a better idea of how to finish the motion.
- Describe the audio. Use clear descriptions for ambient sounds, music, audio, and speech. For dialogue, place the text between quotation marks and (if required) mention the language and accent you would like the character to have.

###### PROMPT: INT. OVEN – DAY. Static camera from inside the oven, looking outward through the slightly fogged glass door. Warm golden light glows around freshly baked cookies. The baker’s face fills the frame, eyes wide with focus, his breath fogging the glass as he leans in. Subtle reflections move across the glass as steam rises. Baker (whispering dramatically): “Today… I achieve perfection.” He leans even closer, nose nearly touching the glass. “Golden edges. Soft center. The gods themselves will smell these cookies and weep.” Baker: “Wait—” (beat) “Did I… forget the chocolate chips?” Cut to side view — coworker pops into frame, chewing casually. Coworker (mouth full): “Nope. You forgot the sugar.” Quick zoom back to the baker’s horrified face, pressed against the oven door, as cookies deflate behind the glass. Steam drifts upward in slow motion. pixar style acting and timing

## How should you write an LTX-2 prompt for best results?

For the best LTX-2 results, write a single flowing paragraph of 4 to 8 descriptive sentences in the present tense, and iterate.

- Keep your prompt in a single flowing paragraph to give the model a cohesive scene to work with.
- Use present tense verbs to describe movement and action.
- Match your detail to the shot scale. Close-ups need more precise detail than wide shots.
- When describing camera movement, focus on the camera’s relationship to the subject.
- Expect to write 4 to 8 descriptive sentences to cover all the key aspects of the prompt.
- Don’t be afraid to iterate! LTX-2 is designed for fast experimentation, so refining your prompt is part of the workflow.

###### PROMPT: NT. DAYTIME TALK SHOW SET – AFTERNOON Soft studio lighting glows across a warm-toned set. The audience murmurs faintly as the camera pans to reveal three guests seated on a couch — a middle-aged couple and the show’s host sitting across from them. The host leans forward, voice steady but probing: Host: “When did you first notice that your daughter, Missy, started to spiral?” The woman’s face crumples; she takes a shaky breath and begins to cry. Her husband places a comforting hand on her shoulder, looking down before turning back toward the host. Father (quietly, with guilt): “We… we don’t know what we did wrong.” The studio falls silent for a moment. The camera cuts to the host, who looks gravely into the lens. Host (to camera): “Let’s take a look at a short piece our team prepared — chronicling Missy’s downward path.” The lights dim slightly as the camera pushes in on the mother’s tear-streaked face. The studio monitors flicker to life, beginning to play the segment as the audience holds its breath.

## Which style terms work with LTX-2?

LTX-2 responds to named animation, stylized and cinematic genres. This is not an exhaustive list; use it as examples of how to craft the result you’re looking for.

### Categories

Animation: stop-motion, 2D/3D animation, claymation, hand-drawn

###### PROMPT: Pinocchio is sitting in an interrogation room, looking nervous, and slightly sweating. He's saying very quietly to himself "I didn't do it... I didn't do it... I'm not a murderer". Pinocchio's nose is quickly getting longer and longer. The camera is zooming in on the double sided mirror in the back of the room, The mirror is turning black as the camera approaches it, and exposes a blurry silhouette of two FBI detectives who stand in the dark lit room on the other side. One of them is saying "I'm telling you, I have a feeling something is off with this kiddo

Stylized: comic book, cyberpunk, 8-bit pixel, surreal, minimalist, painterly, illustrated

###### PROMPT: ‍ The young african american woman wearing a futuristic transparent visor and a bodysuit with a tube attached to her neck. she is soldering a robotic arm. she stops and looks to her right as she hears a suspicious strong hit sound from a distance. she gets up slowly from her chair and says with an angry african american accent: "Rick I told you to close that goddamn door after you!". then, a futuristic blue alien explorer with dreadlocks wearing a rugged outfit walks into the scene excitedly holding a futuristic device and says with a low robotic voice: "Fuck the door look what I found!". the alien hands the woman the device, she looks down at it excitedly as the camera zooms in on her intrigued illuminated face. she then says: "is this what I think it is?" she smiles excitedly. sci-fi style cinematic scene

Cinematic: period drama, film noir, fantasy, epic space opera, thriller, modern romance, experimental film, arthouse, documentary

###### PROMPT: Cinematic action packed shot. the man says silently: "We need to run." the camera zooms in on his mouth then immediately screams: "NOW!". the camera zooms back out, he turns around, and starts running away, the camera tracks his run in hand held style. the camera cranes up and show him run into the distance down the street at a busy New York night.

### Visual details

- Lighting conditions: flickering candles, neon glow, natural sunlight, dramatic shadows
- Textures: rough stone, smooth metal, worn fabric, glossy surfaces
- Color palette: vibrant, muted, monochromatic, high contrast
- Atmospheric elements: fog, rain, dust, particles, smoke

###### PROMPT: The camera opens in a calm, sunlit frog yoga studio. Warm morning light washes over the wooden floor as incense smoke drifts lazily in the air. The senior frog instructor sits cross-legged at the center, eyes closed, voice deep and calm. “We are one with the pond.” All the frogs answer softly: “Ommm...” “We are one with the mud.” “Ommm...” He smiles faintly. “We are one with the flies.” A quiet pause. The camera slowly pans to the side — one frog twitches, eyes darting. Suddenly — *thwip!* — its tongue snaps out, catching a fly mid-air and pulling it into its mouth. The master exhales slowly, still serene. “But we do not chase the flies…” Beat. “…not during class.” The guilty frog freezes, then lowers its head in visible shame, folding its hands back into the meditative pose. The other frogs resume their chant: “Ommm...” Camera holds for a moment on the embarrassed frog, eyes closed too tightly, pretending nothing happened.

### Sound and voice

- Setting: Ambient coffeeshop noises, dripping rain and wind blowing, forest ambience with birds singing
- Dialogue style: Energetic announcer, resonant voice with gravitas, distorted radio-style, robotic monotone, childlike curiosity
- Volume: quiet whisper, mutters, shouts, screams

###### PROMPT: A warm, intimate cinematic performance inside a cozy, wood-paneled bar, lit with soft amber practical lights and shallow depth of field that creates glowing bokeh in the background. The shot opens in a medium close-up on a young female singer in her 20s with short brown hair and bangs, singing into a microphone while strumming an acoustic guitar, her eyes closed and posture relaxed. The camera slowly arcs left around her, keeping her face and mic in sharp focus as two male band members playing guitars remain softly blurred behind her. Warm light wraps around her face and hair as framed photos and wooden walls drift past in the background. Ambient live music fills the space, led by her clear vocals over gentle acoustic strumming.

### Technical style markers

- Camera language: follows, tracks, pans across, circles around, tilts upward, pushes in, pulls back, overhead view, handheld movement, over-the-shoulder, wide establishing shot, static frame
- Film characteristics: jittery stop-motion, pixelated edges, lens flares, film grain
- Scale indicators: expansive, epic, intimate, claustrophobic
- Pacing and temporal effects: slow motion, time-lapse, rapid cuts, lingering shot, continuous shot, freeze-frame, fade-in, fade-out, seamless transition, dynamic movement, sudden stop
- Specific visual effects (if relevant): particle systems, motion blur, depth of field

###### PROMPT: An animated cinematic shot. a robot, walks slowly, the camera dollys back and keep the robots slow walk in a medium shot. the robot start running slowly and heavily. it then stops, and the camera keeps dollying back, until a blue similiar robot appears in an over the shoulder shot.

## What works well with LTX-2?

LTX-2 works well with cinematic compositions, emotive single-subject moments, atmospheric settings, clear camera language, named visual styles, specific lighting and voice.

- Cinematic compositions: wide, medium, and close-up shots with thoughtful lighting, shallow depth of field, and natural motion.
- Emotive human moments: LTX-2 excels at single-subject emotional expressions, subtle gestures, and facial nuance.
- Atmosphere & setting: weather effects like fog, mist, golden hour light, soft shadows, rain, reflections, and ambient textures all help ground the scene.
- Clean, readable camera language: clear directions like “slow dolly in,” “handheld tracking,” or “over-the-shoulder” improve consistency.
- Stylized aesthetics: painterly, noir, analog film look, fashion editorial, pixelated animation, or surreal art styles work especially well when named early in the prompt.
- Lighting and mood control: backlighting, color palettes, soft rim light, flickering lamps. These anchor tone better than generic mood words.
- Voice: characters can talk and sing in various languages.

###### PROMPT: EXT. SMALL TOWN STREET – MORNING – LIVE NEWS BROADCAST The shot opens on a news reporter standing in front of a row of cordoned-off cars, yellow caution tape fluttering behind him. The light is warm, early sun reflecting off the camera lens. The faint hum of chatter and distant drilling fills the air. The reporter, composed but visibly excited, looks directly into the camera, microphone in hand. Reporter (live): “Thank you, Sylvia. And yes — this is a sentence I never thought I’d say on live television — but this morning, here in the quiet town of New Castle, Vermont… black gold has been found!” He gestures slightly toward the field behind him. Reporter (grinning): “If my cameraman can pan over, you’ll see what all the excitement’s about.” The camera pans right, slowly revealing a construction site surrounded by workers in hard hats. A beat of silence — then, with a sudden roar, a geyser of oil erupts from the ground, blasting upward in a violent plume. Workers cheer and scramble, the black stream glistening in the morning light. The camera shakes slightly, trying to stay focused through the chaos. Reporter (off-screen, shouting over the noise): “There it is, folks — the moment New Castle will never forget!” The camera catches the sunlight gleaming off the oil mist before pulling back, revealing the entire scene — the small-town skyline silhouetted against the wild fountain of oil.

## What should you avoid with LTX-2?

With LTX-2, avoid emotion labels, readable text and logos, chaotic physics, crowded scenes, conflicting light sources and overcomplicated prompts.

- Internal states: avoid emotional labels like “sad” or “confused” without describing visual cues. Use posture, gesture, and facial expression instead.

- Text and logos: LTX-2 does not currently generate readable or consistent text. Avoid signage, brand names, or printed material.
- Complex physics or chaotic motion: non-linear or fast-twisting motion (e.g., jumping, juggling) can lead to artifacts or glitches. However, dancing can work well.
- Scene complexity overload: too many characters, layered actions, or excessive objects reduce clarity and model accuracy.
- Inconsistent lighting logic: avoid mixing conflicting light sources (e.g., “a warm sunset with cold fluorescent glow”) unless clearly motivated.
- Overcomplicated prompts: the more actions, characters, or instructions you add, the higher the chance some of them won’t be seen in the output. Begin with simple things and layer on additional instructions as you iterate.

## LTX-2 prompting FAQ

### Is LTX-2 still the current LTX model?

No. LTX-2 is a legacy model. LTX-2.5, released August 11, 2026, is the current LTX model, and LTX-2.3 is the previous model, still supported. New projects should start with LTX-2.5 and the LTX-2.5 prompt guide.

### How long should an LTX-2 prompt be?

An LTX-2 prompt should usually be 4 to 8 descriptive sentences in one flowing paragraph. Close-ups and dialogue scenes need more detail than wide shots.

### How do you write dialogue in an LTX-2 prompt?

Write LTX-2 dialogue inside quotation marks, attach it to a described character, and name the language or accent if it matters. Add acting cues between lines, such as “A beat. He glances aside, then mutters…”, to control pacing.

### How do you show emotion in an LTX-2 prompt?

Show emotion in an LTX-2 prompt through physical cues such as posture, gesture and facial expression. “Eyes brimming with tears, shoulders trembling” works better than “sad” or “heartbroken”.

### Can LTX-2 generate readable text or logos?

No. LTX-2 does not reliably generate readable or consistent text, so avoid signage, brand names and printed material, and add text in post. LTX-2.5 improves short-text accuracy, but exact spelling is still not guaranteed.

### Do LTX-2 prompts work with LTX-2.5?

Yes, as a starting point. The core prompt structure (shot, scene, action, characters, camera, audio in one flowing paragraph) carries over to LTX-2.5. LTX-2.5 adds native multi-shot generation and an optional prompt enhancer, covered in the LTX-2.5 prompt guide.

## Summary

LTX-2 is a legacy LTX model; LTX-2.5 is current and LTX-2.3 is the previous, still-supported model. For LTX-2, write one flowing, present-tense paragraph of 4 to 8 sentences covering shot, scene, action, characters, camera movement and audio. Put dialogue in quotation marks, show emotion through physical cues, name styles early, and avoid readable text, chaotic physics, crowded scenes and conflicting lighting. For the current model, use the LTX-2.5 prompt guide.

LTX Team
