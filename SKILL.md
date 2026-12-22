---
name: kinetic-typography
description: "Animate type that stays readable: word, line and grapheme splitting, reading-time budgets, voice-over and beat-synced captions, entrances, tracking and variable-font motion in Remotion or GSAP. Use for supers that flash past, broken emoji or scripts, caption timing, jittery text. Not for 3D text (3d-typography), shape motion graphics (motion-graphics), writing copy (commercial-copywriting) or logo animation (cinematic-logo-reveals)."
license: MIT
compatibility: "Scripts need Python 3.10 or newer. Video templates need Node.js with Remotion 4 or GSAP 3.13 or newer and a Chrome browser; preview GIFs need FFmpeg."
metadata:
  author: cbevss
  version: "1.0.0"
  collection: cinematic-production-skills
  category: motion-graphics
---

# Kinetic typography

Animate words so that they arrive with intent and can still be read once, at speed, by someone who is also watching a picture. The core principle: reading time is bought with stillness. Budget the hold first, then spend what remains on motion.

## Settle first

Inspect the project: renderer (Remotion, GSAP, other), frame size and rate, fonts and their licences, existing motion conventions. Ask only what the files cannot answer: Where does it run (TV market, feed, web)? Is the text legally required? Is there voice-over with timestamps, or a music track? Which languages? `templates/type-brief.md` lists these.

## Choose the approach

| Need | Use | Avoid |
|---|---|---|
| Video file from React | `templates/remotion` | CSS animations, timers |
| Web page or existing GSAP project | `templates/gsap` with SplitText | hand-rolled splitting with `split('')` |
| Text following speech | `scripts/caption_frames.py`, whole phrase visible, active word marked | one word at a time for long copy |
| Legal or qualifying text | hard cut in and out, plain face, sentence case, bottom centre, `bcap` rule | fades (BCAP advises against them), staggers, pops, typing |
| Headline | one entrance from the vocabulary, one exit | a different effect on every line |

## Workflow

1. **Copy and breaks.** Final wording, line breaks by phrase. Exit check: two lines or fewer, approved text.
2. **Budget.** `reading_time.py check` on the schedule. `in_anim` is the whole entrance: preset seconds + min(stagger × (pieces − 1), 0.7), e.g. 0.66 s for a four-word `rise`. Cut words before cutting time. Exit check: exit code 0.
3. **Type.** Size from the x-height, safe area, contrast on the worst frame. Exit check: size at or above the script's figure; 4.5:1.
4. **Split.** By line or word unless the effect needs letters; graphemes, never code units; words whole for Arabic and Indic scripts. Exit check: pieces join back to the original.
5. **Motion.** Pick presets (`references/workflows.md`). Transforms and opacity only; no per-frame reflow. Exit check: settled frame identical to unanimated setting.
6. **Sync.** Captions from timestamps; arrivals on beats, started 2 to 4 frames early. Exit check: warnings resolved or accepted with a reason.
7. **Render and check.** Step through first and last frames, then watch once without pausing. Exit check: `references/quality-control.md`.

## Rules and reasons

- Count only still, fully visible time: nobody reads a word mid-blur.
- Count all text on screen together: the eye has to get through all of it. `check` does this for overlapping supers; add captions and text in the picture to the schedule yourself.
- Stagger a whole line within 0.7 s: longer and the end arrives after the start has been read and left.
- Exit faster than entrance, as one block: it carries no new information.
- One focal point at a time: overlapping entrances are both read late.
- Never animate `letter-spacing`, `font-size` or `font-weight` without reserving space: reflow shimmers.
- Load the font before splitting or measuring: fallback metrics give wrong breaks and sizes.
- Every frame a pure function of the frame number: renderers capture out of order.
- Keep the full string as the accessible name of split web text, on a heading or other element that may be named (not a bare `div` or `p`).
- Do not present the `ad` rule as a standard; it is an editorial default. UK TV legal text uses `bcap`; other markets need their own guidance.

## Failure, cause, fix

| Failure | Cause | Fix |
|---|---|---|
| Super "was there" but nobody read it | hold computed including the animation | subtract entrance and exit |
| Broken emoji or accents | code-unit split | graphemes |
| Line shifts when motion ends | kerning or ligatures differ between states | split from frame 0 |
| Shimmering text | layout animated | transforms; reserved width |
| Clipped descenders | tight mask | pad mask, negative margin |
| Flicker in render | CSS or wall-clock animation | `useCurrentFrame()`, or paused GSAP timeline and `seek` |
| Captions feel late | started on the audio frame with an entrance on top | lead 2 frames, short or no entrance |

## Acceptance criteria

Every super passes its reading rule; captions at or under 20 characters per second and at least 1 s per page; x-height at least 30 px at 1080 lines for broadcast; contrast at least 4.5:1, or 3:1 for large text, dimmed caption words included; nothing outside the safe area; no more than 3 flashes per second; pieces rejoin to the source text; one full-speed viewing reads cleanly.

## Scripts

```bash
python "${CLAUDE_SKILL_DIR}/scripts/reading_time.py" text "Order by Friday" --rule ad --fps 30
python "${CLAUDE_SKILL_DIR}/scripts/reading_time.py" check supers.json
python "${CLAUDE_SKILL_DIR}/scripts/reading_time.py" size --video-height 1920 --video-width 1080 --x-height 0.546875
python "${CLAUDE_SKILL_DIR}/scripts/split_text.py" "Fizz, fine coffee" --keep-ligatures
python "${CLAUDE_SKILL_DIR}/scripts/caption_frames.py" words.json --fps 30 --beats beats.json --out plan.json
python "${CLAUDE_SKILL_DIR}/scripts/graphemes.py" "text to inspect"
python "${CLAUDE_SKILL_DIR}/scripts/make_preview.py" spot.mp4 --gif preview.gif
```

Languages without spaces (Japanese, Chinese, Thai): `--rule subtitle --cps N`, or `"cps"` in the schedule. `check` exits 1 when a super is too short and 2 on bad input. `build_grapheme_tables.py` regenerates `grapheme_tables.py` for a newer Unicode version.

To use the Remotion template, copy `templates/remotion` into the project, `npm install`, set the frame size and rate in `src/Root.tsx`, replace the props (shape in `src/demo-props.json`; `captions` is the output of `caption_frames.py`), add any legal line as a plain element in its own `Sequence` (the template has none), then `npx remotion render src/index.ts Spot out/spot.mp4 --props=props.json`. Remotion needs a paid licence for organisations of four or more people; tell the user before choosing it.

## Read when

| File | Open when |
|---|---|
| `references/fundamentals.md` | setting durations, sizes, splitting or variable fonts |
| `references/workflows.md` | building supers, captions, beat cuts or localised versions |
| `references/advanced-techniques.md` | tracking, weight, masks, determinism, contrast, accessibility |
| `references/quality-control.md` | before delivery |
| `references/troubleshooting.md` | something looks wrong |
| `references/compatibility.md` | versions and licences |
| `references/sources.md` | a figure needs a citation |
| `templates/remotion/src/kinetic/presets.json` | choosing or tuning entrances |
| `templates/gsap/kinetic-gsap.js` | GSAP implementation |
| `templates/type-brief.md` | gathering requirements |
| `templates/supers-schedule.schema.json` | writing a schedule file |
| `examples/basic/README.md` | checking a schedule |
| `examples/intermediate/README.md` | comparing entrances side by side |
| `examples/advanced/README.md` | a complete spot with captions |

## Related skills

`motion-graphics` (layout, shapes, lower thirds), `3d-typography` (extruded text), `commercial-copywriting` (the words), `cinematic-logo-reveals`, `audio-beat-analysis` (beat times), `advanced-animation-easing` (curves and springs). If one is not installed, say where the boundary is and carry on with the basics.
