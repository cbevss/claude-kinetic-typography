# Fundamentals

## The time budget of one super

```
total = entrance + hold + exit
hold  = the time the whole line is fully visible and still
```

Only the hold counts as reading time. A 3 s slot with a 0.6 s staggered entrance and a 0.2 s exit is a 2.2 s hold.

## Published reading-rate figures

| Source and scope | Figure | What it is for |
|---|---|---|
| BCAP, UK TV supers | 0.2 s per word (5 words per second) plus a recognition period of 2 s for 9 words or fewer, 3 s for 10 or more; at least 2 s more for a particularly significant qualifier | Legal and qualifying text |
| BCAP, more than two full-length lines | 4 words per second plus recognition, and at least 16 SD lines of height | Text blocks |
| BBC subtitle guidelines | 160 to 180 words per minute recommended; aim for at least 0.3 s per word | Subtitles that follow speech |
| Netflix English (USA) | up to 20 characters per second for adult programmes, 17 for children's; 42 characters per line; two lines | Subtitles that follow speech |
| Netflix, other languages (adult) | Japanese 4, Simplified Chinese 9, Korean 12 characters per second; 13, 16 and 16 characters per line | Localised subtitles; pass as `--cps` / `--max-cps` |
| Netflix timing | at least 20 frames on screen; at least 2 frames between events; gaps under half a second closed to 2 frames | Subtitle rhythm |
| Brysbaert 2019, meta-analysis | 238 words per minute silent non-fiction, 260 fiction, 183 aloud (adults, English) | Why advert supers need slack: viewers are also watching pictures |

A super in an advert is not a subtitle. The viewer has to notice it, move their eyes to it and share attention with the picture, which is why BCAP adds a recognition period on top of a fast per-word rate. A subtitle reader is already looking in the right place.

The `ad` rule in `scripts/reading_time.py` (0.6 s plus 0.3 s per word, minimum 1.0 s) is an editorial default chosen for this skill: the BBC per-word figure plus an allowance to find the text. It is not a standard and it is shorter than BCAP. Use `bcap` for anything a regulator could ask about.

## Counting words

BCAP counts every piece of text on screen at the same time, including text in the creative, but not brand names or logos, and not incidental packaging text. Numbers count as spoken words ("£9.99" is three: nine, ninety, nine; "1,255" is three: twelve, fifty, five); symbols such as £ and % do not count; a URL, email address or common abbreviation counts as one. `reading_time.py` implements this as far as text alone allows; pass brand names with `--exclude`.

`check` compares each super's own still time with every word that shares the screen with it at any point. A legal line held under three successive headlines is therefore charged for all three, and each headline for the legal line: longer than BCAP strictly asks, but the viewer has to read it all.

BCAP also says to avoid fading supers (time below full strength does not count), and asks for a plain typeface, sentence case and a position at bottom centre. For non-European scripts its rule of thumb is 34 lines, 30 on a block.

## Size

BCAP sets the preferred minimum text height for UK TV supers at 30 lines of a 1080-line picture (26 on a single-colour opaque block). The height is measured on flat-topped letters such as x, so it is the x-height, not the font size:

```
font size (px at 1080) = 30 / (x-height / em)
```

Inter measures 0.546875, so the minimum is 55 px. A face with a small x-height needs a larger size for the same legibility. `reading_time.py size` does the arithmetic. The BBC sizes subtitles as a line height of 7 to 8 per cent of picture height for 16:9 and 3.9 to 4.5 per cent for 9:16. Neither is a rule for vertical social advertising; there, pass `--video-width` so the short side sets the scale (otherwise a 1080x1920 frame asks for 98 px), check on a phone at arm's length and see `social-media-advertising` for platform overlays.

## Position

EBU R 95 puts graphics inside a safe area 5 per cent in from every edge of a 16:9 frame (96 px left and right, 54 px top and bottom at 1920x1080). Social platforms overlay far more of a vertical frame than that.

## What a "character" is

| Text | Code points | Visible characters |
|---|---|---|
| e plus combining acute | 2 | 1 |
| flag | 2 regional indicators | 1 |
| family emoji | 5 (three people, two joiners) | 1 |
| Devanagari "namaste" | 6 | 3 grapheme clusters |

Split by extended grapheme cluster (Unicode UAX #29): `Intl.Segmenter` in JavaScript, `scripts/graphemes.py` in Python. `text.split('')` and Python's `list(text)` are both wrong. Engines ship different Unicode versions, so a very new emoji may split differently between them.

A grapheme cluster is still not always safe to animate alone. Arabic letters change shape with their neighbours, and Indic words are drawn as joined wholes. Animate those by word.

## Kerning, ligatures and tracking

- Separate inline boxes may lose kerning or ligatures between them; lines can change width at the moment of splitting. Either split from the first frame (never swap a whole line for a split one on screen) or turn kerning and ligatures off on both states.
- CSS does not apply optional ligatures when letter-spacing is not zero, so animating `letter-spacing` across zero can make a ligature snap in on the last frame.
- Capitals and small text need a little positive tracking; large display type usually takes slightly negative tracking. Judge at output size.

## Variable fonts

| Axis | Tag | Changes line width | Safe to animate |
|---|---|---|---|
| Weight | wght | yes, in most families | with reserved space |
| Width | wdth | yes, by design | only alone on a line |
| Optical size | opsz | yes | set it to match size; do not animate |
| Grade | GRAD (custom) | no, by design of the axis | yes |

Use `font-weight` and `font-stretch` for registered axes and `font-variation-settings` for custom ones. Each `font-variation-settings` declaration replaces the whole list.
