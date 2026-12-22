import React from 'react';
import {useCurrentFrame} from 'remotion';

export type CaptionWord = {text: string; startFrame: number; endFrame: number};
export type CaptionPage = {text: string; startFrame: number; endFrame: number; words: CaptionWord[]};

/**
 * One whole phrase on screen, the spoken word marked. Frames are absolute and
 * half-open, exactly as scripts/caption_frames.py writes them. Only colour and a
 * transform change, so no word ever moves its neighbours.
 */
export const WordCaptions: React.FC<{pages: CaptionPage[]; accent: string; style?: React.CSSProperties}> = (
  {pages, accent, style},
) => {
  const frame = useCurrentFrame();
  const page = pages.find((p) => frame >= p.startFrame && frame < p.endFrame);
  if (!page) return null;
  return (
    <div style={{textAlign: 'center', ...style}}>
      {page.words.map((word, i) => {
        const active = frame >= word.startFrame && frame < word.endFrame;
        return (
          <React.Fragment key={i}>
            {i > 0 ? ' ' : null}
            <span style={{display: 'inline-block', color: active ? accent : undefined,
              opacity: frame >= word.startFrame ? 1 : 0.55,
              transform: active ? 'translateY(-0.06em)' : 'none'}}>{word.text}</span>
          </React.Fragment>
        );
      })}
    </div>
  );
};
