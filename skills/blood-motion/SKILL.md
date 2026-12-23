---
name: blood-motion
description: Create or improve narrated animated explainers, illustrated podcasts and Kurzgesagt-inspired science videos with Blood, original SVG artwork, timed sound effects, music, captions and MP4 export. Use when asked for a Blood animation, a colorful vector explainer video, or a motion upgrade to one.
---

# Blood Motion

Deliver a playable film and editable source when the user asks for a video. For a planning or research request, stay at that stage. Resolve paths from this skill’s directory. Work in a separate project, never inside the installed skill.

## Start with the story

- Read the brief and existing project. Preserve approved narration, clips, timing and character designs when revising animation. Keep previous exports until the revision passes review.
- For a source recap, check the actual recording or transcript. Keep a short source map with timestamps. Separate quotations, paraphrases, speculative claims and illustrative examples. Use authorized clips only. An animated pair of microphones can carry an interview without depicting the speakers. Translate excerpts when the narration is in another language.
- Pick a visual question. Write one action per beat, name the focal object and decide how its final position leads into the next shot. For reference-driven work, study neighboring frames for timing, staging and camera direction. Draw original subjects, sets and props. Keep the look independent of any channel’s branding or recurring characters.

## Build a first shot

For a new project run the following with SKILL_DIR set to the absolute folder containing this file.

```sh
python3 "$SKILL_DIR/scripts/new.py" my-film
cd my-film
python3 render.py draft
```

This first render is a toolchain check. Replace the eclipse story and design bespoke shots for the requested topic. Read [production.md](references/production.md) for tool setup, storyboard fields, voice options, scene signatures and troubleshooting. Use existing build commands for an existing film.

Use [direction.md](references/direction.md) when designing or revising shots. Start with the most demanding action. Check the beginning, peak and landing at full resolution before extending it across the film. Keep narration, spatial relationships and the main action legible at phone size.

## Time the film and deliver

1. Set the voice early. Use the user's supplied audio or requested voice. For English narration with local Kokoro available, use `--narrate` on every render, including stills. The default local voice is af_heart. If voice was requested, resolve missing narration before calling a music-only draft finished.
2. Edit `story.json`, `scenes.blood`, the SVG definitions and sound cues. Let measured audio extend shot durations. Check that the reveal lands on the spoken idea. Break up long shots with a change of scale, reaction or physical consequence.
3. Render a draft and inspect adjoining frames around cuts. Listen to the result when playback is available. Adjust the music and pacing, fix clipping and check translated text against captions.
4. Render `python3 render.py final --narrate` for local speech, or omit the flag for supplied WAVs or deliberately unvoiced films. The renderer runs Blood checks and tests, guards frame corners, validates stream timing and decodes the MP4. Inspect the result too. A successful encode cannot judge composition or factual accuracy.
5. Give the user the full MP4, editable project location and any relevant limitations. Keep source notes with factual work. If a separate social cut was requested, preserve complete thoughts and verify current platform constraints. Publishing requires separate user intent.
