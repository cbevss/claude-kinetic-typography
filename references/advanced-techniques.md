# Advanced techniques

## Hierarchy through time

Give the viewer one thing to read at a time. The second element starts after the first has settled, plus at least 6 frames. Two entrances that overlap compete and both are read late.

## Animate transforms, not layout

Changing `letter-spacing`, `font-size`, `font-weight` or `width` per frame reflows the line: glyphs snap to new positions and a centred line shimmers. Instead:

| Effect | Do |
|---|---|
| Tracking settle | `translateX((i - (n - 1) / 2) * spread * (1 - t))` per letter (`TrackingSettle.tsx`) |
| Weight swell | reserve the widest state with a hidden copy in the same grid cell (`WeightSwell.tsx`) |
| Size emphasis | `transform: scale()` on the word, with space around it |
| Active word | colour and a small `translateY`; no weight change |

Scaling text up: author it at the largest size and scale down, so it is rasterised once at full resolution.

## Masks

A masked rise needs the mask larger than the glyphs. Inter's descenders and accents extend past a 1.0 line box: pad the mask and cancel the padding with an equal negative margin (`KineticText.tsx` and `kinetic-gsap.js` use 0.2em above, 0.18em below). The padding is also a window: text parked one line height down shows its accents through the bottom of the mask before its cue. `rise` therefore starts 1.35 line heights down; at 1.05 the rings and acutes of "Épgy Åland" were visible on frame 0. Test with that string, at your real line height, on the first and the settled frame.

## Determinism

Remotion renders frames out of order across tabs. Derive everything from `useCurrentFrame()`; CSS transitions, CSS animations and timers flicker or freeze. GSAP timelines must be built paused and seeked to `frame / fps`.

Load fonts before measuring or splitting. `loadFont()` from `@remotion/fonts` blocks the render; `measureText` and `fitText` results are only right after it resolves, with identical family, size, weight and letter-spacing in measurement and markup. `useFontReady.ts` wraps this.

## Easing that matches across tools

`cubic-bezier(0.16, 1, 0.3, 1)` is `Easing.bezier(0.16, 1, 0.3, 1)` in Remotion and `CustomEase.create('name', '0.16,1,0.3,1')` in GSAP. Sampled at 0.1, 0.25, 0.5 and 0.75 the two agreed within 0.0004 here.

Springs: Remotion's `spring()` defaults are mass 1, damping 10, stiffness 100, which overshoots. For type, either raise damping to at least 20, the critical value `2 * sqrt(stiffness * mass)`, or set `overshootClamping: true`; a word that wobbles is being read while it moves. `advanced-animation-easing` owns the curve mathematics.

## Contrast over footage

In order of preference: choose a calm area of frame and grade it; a soft gradient behind the text; an opaque block (BCAP allows 26 lines of height on one, instead of 30); a shadow. For UK TV legal text go straight to the block: BCAP does not accept edging or shadow as a substitute for it. Outlines thicker than a few per cent of the size fill the counters.

## Flashing

Word-by-word hard cuts between high-contrast full-frame backgrounds can flash. WCAG 2.3.1 allows no more than three general or red flashes in any one-second period (or a flashing area small enough to be below threshold). At 120 BPM a background flip every beat is 2 changes per second; at double time it is not safe. Broadcast has its own tests; see `quality-control.md`.

## Accessibility of split text on the web

Splitting turns a heading into dozens of fragments. Keep the full string as the accessible name and hide the fragments (SplitText `aria: 'auto'`; `aria-label` plus `aria-hidden` in React). ARIA 1.2 prohibits `aria-label` on generic and paragraph roles, so split a heading, or put the full string in a visually hidden element beside the hidden fragments; a label on a `div` or `p` can be ignored. Auto mode does not preserve nested links or emphasis. Honour `prefers-reduced-motion` by showing the final state, and provide pause or stop for motion that starts automatically and lasts more than five seconds (WCAG 2.2.2).
