import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {units} from './split';

/**
 * Letters start spread apart and close up. Each letter is moved with a transform,
 * so layout never reflows and there is no sub-pixel re-centring jitter.
 */
export const TrackingSettle: React.FC<{text: string; frames: number; spreadEm?: number; style?: React.CSSProperties}> = (
  {text, frames, spreadEm = 0.12, style},
) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, frames], [0, 1], {
    easing: Easing.bezier(0.16, 1, 0.3, 1), extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  const letters = units(text.replace(/ /g, '\u00a0'), false);
  const middle = (letters.length - 1) / 2;
  return (
    <div role="img" aria-label={text} style={{whiteSpace: 'pre', fontKerning: 'none', ...style, opacity: t}}>
      {letters.map((letter, i) => (
        <span key={i} aria-hidden style={{display: 'inline-block', whiteSpace: 'pre',
          transform: `translateX(${(i - middle) * spreadEm * (1 - t)}em)`}}>{letter}</span>
      ))}
    </div>
  );
};
