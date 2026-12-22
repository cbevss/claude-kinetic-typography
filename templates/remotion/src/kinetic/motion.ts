// The entrance and exit vocabulary as pure functions of the frame number.
import type {CSSProperties} from 'react';
import {Easing, interpolate} from 'remotion';
import presets from './presets.json';

export type EntranceName = keyof typeof presets.entrances;
type State = {opacity?: number; y?: number; scale?: number; blur?: number};

const curve = ([a, b, c, d]: number[]) => Easing.bezier(a, b, c, d);

/** Delay between items, shrunk so a long line never staggers for more than the cap. */
export const staggerSeconds = (count: number, stagger: number, cap = presets.maxStaggeredSeconds) =>
  count > 1 ? Math.min(stagger, cap / (count - 1)) : 0;

export const entranceFrames = (name: EntranceName, count: number, fps: number): number => {
  const p = presets.entrances[name];
  const cap = name === 'type' ? Infinity : presets.maxStaggeredSeconds;
  return Math.ceil((p.seconds + staggerSeconds(count, p.stagger, cap) * Math.max(0, count - 1)) * fps - 1e-6);
};

// y is a fraction of the line box, blur a fraction of the font size (em).
const toStyle = (from: State, t: number): CSSProperties => ({
  opacity: from.opacity === undefined ? 1 : from.opacity + (1 - from.opacity) * t,
  transform: `translateY(${(from.y ?? 0) * (1 - t) * 100}%) scale(${(from.scale ?? 1) + (1 - (from.scale ?? 1)) * t})`,
  filter: from.blur && t < 1 ? `blur(${from.blur * (1 - t)}em)` : undefined,
});

export const entrance = (name: EntranceName, frame: number, index: number, count: number, fps: number) => {
  const p = presets.entrances[name];
  const cap = name === 'type' ? Infinity : presets.maxStaggeredSeconds;
  const delay = staggerSeconds(count, p.stagger, cap) * index * fps;
  const t = interpolate(frame - delay, [0, Math.max(1, p.seconds * fps)], [0, 1], {
    easing: curve(presets.easing.enter),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const style = toStyle(p.from as State, t);
  // Typing is a hard cut per character, and nothing may show before its delay.
  if (name === 'type') style.opacity = frame >= delay ? 1 : 0;
  else if (p.from && 'opacity' in p.from && frame < delay) style.opacity = 0;
  return style;
};

/** Whole-block exit. Exits are shorter than entrances: the text has been read. */
export const exit = (frame: number, endFrame: number, fps: number): CSSProperties => {
  const length = Math.round(presets.exit.seconds * fps);
  const t = interpolate(frame, [endFrame - length, endFrame], [0, 1], {
    easing: curve(presets.easing.exit),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return {opacity: 1 - t, transform: `translateY(${presets.exit.to.y * t}em)`};
};
