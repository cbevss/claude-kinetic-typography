# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Emoji turn into boxes or two odd glyphs when split | split by code unit or code point | `Intl.Segmenter` or `graphemes.py` |
| Arabic letters appear disconnected | split into letters | animate by word |
| Line jumps sideways when the animation starts or ends | split and unsplit text differ in kerning or ligatures | split from frame 0, or `font-kerning: none; font-variant-ligatures: none` in both states |
| Centred line shimmers during tracking or weight change | layout reflows each frame | transforms per letter; reserve width |
| Accents peek out before a masked word enters | travel shorter than line height plus mask padding | start at least 1.35 line heights down |
| Descenders clipped in a masked reveal | mask equals the line box | pad the mask, cancel with negative margin |
| Wrong font in some rendered frames | frame captured before the font loaded | `loadFont()` and `delayRender` handle |
| `fitText` size differs from the screen | measured before load, or weight and letter-spacing not passed | measure after `useFontReady`, pass the same styles |
| Flicker in Remotion | CSS animation, timers, or unseeded randomness | drive from `useCurrentFrame()`; `random(seed)` |
| GSAP capture shows the final state or nothing | timeline not paused and seeked | `gsap.timeline({paused: true})`, then `seek(t)` |
| Line breaks wrong after SplitText | split before fonts loaded or container resized | await `document.fonts.ready`; `autoSplit: true` with animation in `onSplit` |
| Words run together in captions | inline-block spans with no text node between | render a space between spans |
| Caption flashes for one or two frames | very short word or page | page minimum; merge the word into its neighbour |
| Captions drift late on long 29.97 fps spots | used 30 instead of 30000/1001 | `--fps 30000/1001` |
| A short super fails although a long one overlaps it | each super is judged on its own still time | hold it longer, or merge the two |
| Every page warns about characters per second | voice-over is fast | edit the text, or larger pages; do not shorten the tail |
