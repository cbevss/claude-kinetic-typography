/* The same entrance vocabulary as templates/remotion, built on GSAP SplitText.
 * Load gsap, SplitText and CustomEase first. Presets come from
 * templates/remotion/src/kinetic/presets.json so both renderers share one source. */
(function (root) {
  'use strict';

  const SHAPED = /[\u0590-\u109F\u1780-\u18AF\u1A00-\u1CFF\uA800-\uABFF\uFB1D-\uFDFF\uFE70-\uFEFF]/;
  const TYPES = {line: 'lines', word: 'lines,words', grapheme: 'lines,words,chars'};
  const PART = {line: 'lines', word: 'words', grapheme: 'chars'};

  // options.out: time in seconds at which the exit has finished; leave it out for no exit.
  async function buildKinetic(element, name, presets, options = {}) {
    const preset = presets.entrances[name];
    if (!preset) throw new Error('unknown preset ' + name);
    gsap.registerPlugin(SplitText, CustomEase);
    const ease = CustomEase.create('kt-enter', presets.easing.enter.join(','));
    // Splitting before the font is ready puts line breaks where the fallback font had them.
    const style = getComputedStyle(element);
    // fonts.ready alone can resolve before this face has even been requested.
    await document.fonts.load(style.fontWeight + ' ' + style.fontSize + ' ' + style.fontFamily, element.textContent);
    await document.fonts.ready;
    // Cursive and reordering scripts stay at word level.
    const level = preset.split === 'grapheme' && SHAPED.test(element.textContent) ? 'word' : preset.split;
    const split = SplitText.create(element, {
      type: TYPES[level],
      mask: preset.mask ? PART[level] : undefined,
      aria: 'auto',
    });
    // SplitText clips at the line box. Give each mask the room KineticText.tsx gives, or tight leading cuts descenders.
    for (const mask of split.masks) {
      mask.style.padding = '0.2em 0.06em 0.18em';
      mask.style.margin = '-0.2em -0.06em -0.18em';
    }
    const parts = split[PART[level]];
    const cap = name === 'type' ? Infinity : presets.maxStaggeredSeconds;
    const each = parts.length > 1 ? Math.min(preset.stagger, cap / (parts.length - 1)) : 0;
    const from = preset.from;
    const vars = {duration: preset.seconds, ease: name === 'type' ? 'none' : ease, stagger: each};
    if ('opacity' in from) vars.opacity = from.opacity;
    if ('y' in from) vars.yPercent = from.y * 100;
    if ('scale' in from) vars.scale = from.scale;
    if ('blur' in from) {
      vars.filter = 'blur(' + from.blur * parseFloat(getComputedStyle(element).fontSize) + 'px)';
    }
    // Paused: a capture or render script seeks it, so output does not depend on wall-clock time.
    const timeline = gsap.timeline({paused: true});
    if (name === 'type') {
      gsap.set(parts, {opacity: 0});
      timeline.to(parts, {opacity: 1, duration: 0.001, ease: 'none', stagger: each}, 0);
    } else {
      timeline.from(parts, vars, 0);
    }
    if (options.out !== undefined) {
      const {seconds, to} = presets.exit;
      timeline.to(element, {opacity: to.opacity, y: to.y * parseFloat(style.fontSize), duration: seconds,
        ease: CustomEase.create('kt-exit', presets.easing.exit.join(','))}, options.out - seconds);
    }
    return {timeline, split, level};
  }

  root.buildKinetic = buildKinetic;
})(window);
