# Intermediate: audition the entrance vocabulary with GSAP

Builds every preset in `templates/remotion/src/kinetic/presets.json` with `templates/gsap/kinetic-gsap.js` (GSAP SplitText), seeks each paused timeline to 0.1, 0.25, 0.45 and 1.2 s in headless Chrome, and saves one contact sheet. It also writes `report.json`: how SplitText and `Intl.Segmenter` split awkward strings, the font's x-height ratio and sampled easing values.

Run from this folder. Needs Node.js and an installed Google Chrome (set `BROWSER_CHANNEL=msedge` to use Edge).

```bash
npm install
npm run capture
```

Expected result: `out/entrances.png` (the sheet shown in the repository README) and `out/report.json`.

Status: Tested with Node.js 26.15.1, GSAP 3.15.1, playwright-core 1.66.1, headless Chrome 159, Inter 5.3.2 from Fontsource, Windows 11.
