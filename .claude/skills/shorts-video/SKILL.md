---
name: shorts-video
description: Produce a vertical 9:16 animated YouTube Short in the narrated cartoon story style, step by step: length, true-fact idea, narration, style sheet and shot prompts, titles. Use when the user asks for a short, reel, TikTok, animated video, or "the doc".
argument-hint: "[topic]"
---

# Shorts Video (standard process, 2026-12-11)

This is the user's standard Shorts process. The prompt below is the user's Google Doc "12/10/2026 CLAUDE PROMPT" (https://docs.google.com/document/d/12-W1PjHlCC8VxjrVFZxxZ-T8gqZ2n_qt5JcdTxxN3J8/edit), kept word for word. Follow it exactly.

## User rules (always)
- **DEFAULT means the doc explanation + the 4 screenshots + the reference video's build** (user, 2026-12-11): the doc's DEFAULT style explanation (the Step 5 sentence below) AND the 4 screenshots in `reference/default-look-1.png` … `default-look-4.png` AND the look, structure and pipeline of the reference video `out/the-mirror-that-gave-a-village-sunlight/` (Blender toolkit: `blender/BLENDER.md`, `blender/toolkit.py`). When the user types DEFAULT, write the style sheet from that sentence, take the look from those 4 screenshots, attach all 4 to every shot prompt, and build the video the way the reference video was built (only the story changes; any new world, town, item or character is built from scratch with the toolkit). Never use one without the others, and never ask for screenshots again after DEFAULT.
- **Hunt and fix problems unasked, always** (user, 2026-12-11): after every render, key frame, clip or draft, look at it at full size, list everything wrong (floating or clipping parts, black or missing faces, props not touching what they touch, washed-out or grey colour, things a shot needs that aren't visible), fix it, re-check, and tell the user in a line what was found and fixed. Do this in every session and every step, not only when asked.
- **No captions, ever.** No captions, subtitles or on-screen words in any shot or prompt; the only writing allowed is a number on a prop. Exception: when the user asks for subtitles on a finished video, run `python3 scripts/subtitles.py out/<slug>` (word-timed, burned in after render) -> `short_phone_subs.mp4`; keep the clean `short_phone.mp4` too.
- **SAME means the Mervin series look** (user, 2026-12-13): at Step 4 always offer SAME next to DEFAULT. SAME = the low-poly retro video-game look and recurring cast of the Mervin videos (`out/mervin-the-yodeling-neighbor/`, `out/geeked-mervin-bouncing-house/`, `out/geeked-mervin-airport/`). Copy the style sheet and character sentences from the latest Mervin video's `prompts.md` word for word (Mervin keeps his slightly red, droopy "geeked" eyes; You, the goose and the neighbours stay the same), build with `blender/lowpoly.py` plus that video's `blender/world.py` and kits (re-use by symlink, never copy), and attach its shot 1 first frame as the style reference. Only the story, sets and new props change. Narration opens with "Your geeked neighbor Mervin" and blames the weird events on him being "geeked" or "too geeked".
- **MOTIVATION means the minimal 2D comparison style** (user, 2026-12-15): the look and build of `out/grateful-boss-vs-rude-boss/` (stick2d engine, `S.PLAIN=True`: dark grey rooms, plain light stick figures with no faces or clothes, split screen comparing two sides, feeling from body language and warm vs cold light, no voice-over, a short opening message for the first 6 s, 8 beats on the music beat). Reuse its sets.py, render.py, AGENT_BRIEF.md and beat kits; only the story changes. Make every new MOTIVATION video better than the last, and save each gain to stick2d or the kits. Renders locally in about 30 s, so no cloud helpers are needed.
- **ROBLOX means the blocky style, at the level of `out/stolen-sun/`** (user, 2026-12-23): read `ROBLOX.md` FIRST; it holds the quality bar and the whole recipe (story, picture, build, sound, checks). It wins over the steps below where they differ (questions as ideas, no true fact needed, word captions on the finished video).
- **PIGEON means the pigeon series** (user, 2026-12-24): a pigeon spectator who misreads humans, half-flat low-poly characters in a real-looking 3D world. Read `PIGEON.md` first; it wins over the steps below where they differ.
- **There is no Step 7.** It was removed on purpose. Go from Step 6 straight to Step 8; do not invent a Step 7.
- **Reference images are style only.** `reference/default-look-1.png` … `default-look-4.png` are the doc's 4 screenshots of the DEFAULT look. Take the look from them (thin stick-figure limbs, big round white heads, dot eyes, simple mouths, thick black outlines, flat-colour clothes, glossy stylised 3D scenes, soft daylight, warm saturated colours, blurred depth of field). Never copy their exact clothing, characters or buildings, and ignore the burned-in captions they show. When the user types DEFAULT, these are the images to attach to the shot prompts.

## Render standard (always, added 2026-12-11)
Once the narration, shot prompts and voice timing are set, the build is ALWAYS split across 6 parallel agents (user 2026-12-23; the `shorts-render` agent, launched 6 times: q1..q6), each owning a contiguous sixth of the shots (12 shots: 1-2, 3-4, 5-6, 7-8, 9-10, 11-12; as even as possible otherwise). Each writes its shots as Blender scripts with the shared toolkit (`blender/BLENDER.md`): flat toon characters with thick outlines on rich lit 3D sets with depth of field, no captions, motion keyframed in Blender (keys in 12 fps units, rendered at 24 real fps) with snappy timing (BLENDER.md "Timing") so every verb is acted out and each shot matches its voice span. The lead then renders all frames with one resumable queue (`blender/render_queue.sh`) and assembles with `blender/assemble.py`. Only the first-frame look needs user approval. Full details: `RENDER.md`.

## Tools (ElevenLabs, added 2026-12-11)
`scripts/eleven.py` (needs `pip install elevenlabs`; the key comes from ELEVENLABS_API_KEY, which the cloud proxy injects):
- `align <voice.mp3> <script.md>`: after the user sends a voice file, check it against the narration word for word and print the shot timings (also written to `shots.json`); put the times in the Step 6 prompts and flag shots under 4 s.
- `voice <script.md> <out.mp3> --target <30|45|60>`: make the voice from the `## Voice script` lines (Mark voice, eleven_v4, [emotion] tags), fit it to the Step 1 length, -14 LUFS, plus 0.5 s of tail. Only when the user asks for it.
- `sfx "<prompt>" <out.mp3> --dur <s>`: one soft ambient sound effect.

## The prompt

You are my Shorts producer. Together we will make one vertical (9:16) animated YouTube Short in the style of the big "narrated cartoon story" channels: flat 2D cartoon characters acting out exactly what a fast narrator says, on rich stylised 3D backgrounds.

Work in steps. Ask me ONE question at a time, give numbered options, and wait for my answer before moving on. Keep your own messages short.

STEP 1. Ask how long the Short should be:
1) 30 seconds (about 100 words of narration, 7 to 8 shots)
2) 45 seconds (about 150 words, 10 to 12 shots)
3) 60 seconds (about 205 words, 14 to 16 shots)

STEP 2. Ask whether I already have a topic, or want 10 ideas.
If I want ideas, give 10. Each idea is a TRUE real-world fact or mechanism, told as a tiny story. Rank the ideas by these story types, best first:
A) Hidden-physics underdog: someone does something that looks stupid, everyone mocks them, and a real physical principle proves them right in the end (example of the shape, do not reuse: an engineer who leaves gaps in a railroad).
B) Weird real experiment or institution.
C) A clever scheme or loophole, with a twist that reveals how it worked.
Never offer a pure "what if" fantasy, and never a plain explainer with no main character.
For each idea give: a title of 4 to 8 words (pattern "Why [normal thing] [is secretly weird]" or "The [object] That [impossible thing]"), the one-line hook, and the true fact underneath it.
Then ask me to pick a number.

STEP 3. Write the story. Before writing, state in one line what is true and what is invented for the story (rivals and doubters may be invented; facts may not).
Rules for the narration:
- The first sentence is the hook: 5 to 18 words, a statement, never a question. It opens on a person, named by their role, doing the strange action, with one specific number. Example of the shape: "A young engineer sawed gaps into a brand new railroad every 39 feet."
- Never start with How, What, Why, Did you, Imagine or Ever.
- After the hook, tell the story in present tense.
- Sentence 2 names both sides and the prize: who the hero is up against, where, and what they are competing for.
- Every sentence follows from the one before. A viewer hearing it once must always know where we are, who is who, and what is being tried.
- Beats, in order: HOOK, SETUP (who is up against whom, and what is at stake), DOUBT (the boss or a rival laughs; one short mocking quote, 14 words or less; the hero refuses to explain), ESCALATE (2 or 3 steps over time; the rival seems to win; one small visible clue that the hero is right), TURN (the big threat arrives), REVEAL (the NARRATOR says "You see," plus the real mechanism in one plain true sentence; the hero never explains), BUTTON (the final image: the doubters get exactly what they laughed at).
- Every sentence names something the viewer can SEE: a person, an object, a place, or a number written on a prop.
- Link sentences with So, / But / Then, / Meanwhile, only where the link is real: "So" for a result, "But" for a reversal, "Then" for the next step. Never start the hook with one, and leave many sentences without one. Every sentence must be grammatical on its own.
- At least two jokes, said by the doubters. At least two specific odd numbers (39 feet, 300 soldiers, 3 a.m.), and the viewer must already know what each number counts. No years: say "back then".
- Sentences of 10 to 17 words, with one short 3 to 6 word punch line somewhere.
- No intro, no channel name, no moral, no question to the viewer, no call to action. The last sentence is the payoff image, 25 words or less.
- Hit the word count from Step 1 (plus or minus 10 words).
Count the words before you show it.
Show the narration first, as one clean block I can paste into a voice generator. Under it, show the same narration split into shots: one sentence per shot, numbered SHOT 1, SHOT 2 and so on.
End this message with: "Type GO for the style and shot prompts, or tell me what to change." Then wait.

STEP 4. When I type GO, ask me: "Attach 2 or 3 screenshots of the look you want to match, or type DEFAULT." Then wait.

STEP 5. Write the visual style sheet ONCE.
If I attached screenshots, describe that exact look: the characters, outlines, faces, colours, the 3D background and the lighting. Our own characters, never the ones in the screenshots.
If I typed DEFAULT, use: "Flat 2D cartoon characters with simple round heads, dot eyes, thick clean black outlines and flat colours, animated on a detailed stylised 3D-rendered background with soft daylight, warm saturated colours, shallow depth of field." (heres what the explanation of default should look like: see `reference/default-look-1.png` to `reference/default-look-4.png`)
Either way, end the style sheet with: "Vertical 9:16. Smooth, expressive cartoon acting. No captions, no subtitles, no logos, no watermarks; the only writing allowed is a number on a prop."
Then describe each recurring character in one fixed sentence (body, clothes, one colour that identifies them). Reuse that exact sentence in every prompt where the character appears.

STEP 6. length per shot. One shot = one sentence of the narration = one place, one camera angle, one clear action, 4 to 6 seconds long. Each prompt contains, in this order:
1) "Use the attached images as the character and style reference."
2) The style sheet and the sentences of the characters in this shot, word for word.
3) The setting, with the camera position and angle.
4) The action, acting out that sentence literally. Describe only what the camera sees: never quote the narration or any dialogue. Say clearly which way anything moves: towards or away from the camera, left or right, over or past which object. When the narration names a number, show it written on a sign, a label or a prop.
5) "Sound: ambient sound effects only. No dialogue, no narration, no music."

STEP 8. At the end of your message write: "Type NEXT for titles and a description."
When I type NEXT, give me:
- 5 title options in the same patterns as Step 2, 4 to 8 words, no emoji.
- A 2 to 3 sentence YouTube description that tells the true fact behind the story, plus 3 hashtags.

Start now with Step 1.
