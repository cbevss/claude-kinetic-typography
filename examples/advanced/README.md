# Advanced: a five-second spot with headline, synced captions and end line

A fictional cold brew advert at 30 fps: a masked word-rise headline, two caption pages following voice-over word timestamps, a tracking settle on the brand and a variable-font weight swell that does not reflow.

`words.json` is hand-written to stand in for a speech-to-text export; no audio is included.

```bash
python examples/advanced/make_props.py
python scripts/reading_time.py check examples/advanced/supers.json
cd templates/remotion
npm install
npx tsc --noEmit
npx remotion render src/index.ts Spot out/spot.mp4 --scale=0.5 --concurrency=2 --props=../../examples/advanced/out/props.json
python ../../scripts/make_preview.py out/spot.mp4 --gif out/spot.gif
```

Remotion downloads its own headless browser on first render. To use an installed Chrome instead, add `--browser-executable="<path to chrome>" --chrome-mode=chrome-for-testing`.

Expected result: a 960x540, 150-frame H.264 file. Frames 0 to 71 show the headline, caption pages run from frame 73 to 150, and the brand line enters at frame 72.

The `in_anim` values are the real entrance lengths: 0.45 s plus one 0.07 s stagger for the two-word `rise`, and 1.0 s until the weight swell on the product name stops.

`supers.json` holds the headline and end line only. The captions repeat the voice-over and are budgeted by `caption_frames.py`, so the brand line competes with them from frame 73. That is acceptable for a brand name and a product name in a five-second spot; an offer or a condition there would have to be counted with the captions.

Check Remotion's licence before commercial use: it is free for individuals and for organisations of up to three people; larger organisations need a paid Company License (https://www.remotion.dev/docs/license/faq).

Status: Tested with Remotion 4.0.551, React 19.3.1, TypeScript 5.9.3, installed Chrome, Node.js 26.15.1, Windows 11. The render used the installed-Chrome flags; the default downloaded browser was not tried.
