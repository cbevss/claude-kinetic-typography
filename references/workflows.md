# Workflows

## A. Headline supers for an advert

1. Get final copy. Mark line breaks by phrase ("Steeped while / you sleep"), not by width.
2. Write the schedule as JSON (`templates/supers-schedule.schema.json`) and run `reading_time.py check`. Decide: if a line fails by under 0.3 s, move its out point; if by more, cut words. Do not shrink the entrance below about 0.25 s to make room.
3. Pick one entrance per hierarchy level (table below) and one exit for the whole spot.
4. Set type: size from `reading_time.py size`, two lines at most, inside the safe area, contrast measured against the busiest background frame.
5. Build, render, and step through the first and last three frames of every super.
6. Watch once at full speed on the target device without pausing. Anything you could not read on that single viewing is too short, whatever the calculator says.

| Preset | Splits by | Reads as | Use for | Avoid |
|---|---|---|---|---|
| rise | word, masked | confident, editorial | headlines | tight leading that clips descenders |
| fade | word | quiet | premium, subcopy | busy footage |
| drift | line | calm, grouped | two-line supers | when words must hit beats |
| pop | word | energetic | offers, social | legal text, luxury |
| focus | word | cinematic arrival | one short line | small text; blur costs render time |
| type | grapheme | typed, procedural | interface or search motifs | more than about 6 words |

Exits are shorter than entrances (0.2 s against 0.3 to 0.55 s) and move the block as one: the text has been read, so the exit should not ask for attention.

Stagger is capped at 0.7 s for a whole line: per-item delay is `min(preset stagger, 0.7 / (count - 1))`. Without the cap a 12-word line at 0.07 s takes 1.2 s to finish arriving. `type` is exempt because the typing is the point; count its full duration as entrance.

## B. Captions timed to voice-over

1. Get word timestamps from a speech-to-text tool or an aligner. Correct the text against the script; timing errors of a word or two are common around numbers and names.
2. Plan frames:
   ```bash
   python scripts/caption_frames.py words.json --fps 30 --out plan.json
   ```
3. Read the warnings. Above 20 characters per second the voice is faster than comfortable reading: edit the caption text (keep meaning), raise `--max-words` so pages change less often, or ask for a slower read.
4. Render with `WordCaptions` (`templates/remotion`). The whole phrase is on screen and the spoken word is marked, so a slower reader is not forced to the speaker's pace.
5. Check sync by ear at three points: first word, a mid-clause word, last word.

Some transcription APIs return words without punctuation. The planner then breaks only on pauses and limits: restore punctuation from the script first.

What the planner does: a new page on sentence end, on a pause of 0.5 s or more, at 5 words or 42 characters; words appear 2 frames early (`--lead`; Netflix allows an in-time within 1 to 2 frames of the audio); a page holds 0.4 s after its last word (`--tail`) and at least 1 s where the next page allows; gaps under half a second are closed to 2 frames. Frame ranges are half-open and computed with exact fractions, so `30000/1001` does not drift.

Alternative: `createTikTokStyleCaptions` from `@remotion/captions` pages by duration and silence. Its input is whitespace-sensitive (each word needs a leading space) and the container needs `white-space: pre`.

## C. Cutting type to a beat

1. Get beat times (see `audio-beat-analysis`).
2. Land the moment of arrival on the beat, not the start of the move. With an ease-out curve most of the travel is over early: the skill's enter curve is 83 per cent complete at a quarter of its duration, so start the entrance 2 to 4 frames before the beat at 30 fps.
3. For captions, `--beats beats.json --snap-window 0.08` moves word starts to a beat within 80 ms. Keep the window small; speech sync matters more than the grid.
4. Do not give every beat a new word. Hold on the important one.

## D. Localisation

1. Never reuse timings: recompute every budget on the translated copy. German and French often run longer than English.
2. Line breaks come from a native reader.
3. Right-to-left: set `dir="rtl"`, keep words whole, and reverse the direction of horizontal entrances.
4. Chinese and Japanese have no spaces: the word-based rules refuse them, so budget with the `subtitle` rule and `cps`. `caption_frames.py` and `WordCaptions` join tokens with spaces, so for these languages feed whole phrases as tokens or change the joiner. For breaks, `split_text.py` breaks between ideographs and kana and keeps closing punctuation with the preceding text. For phrase-aware breaks use `Intl.Segmenter` with `granularity: 'word'` and check by eye.
