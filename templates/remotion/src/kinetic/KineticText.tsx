import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {EntranceName, entrance, exit} from './motion';
import presets from './presets.json';
import {splitLines} from './split';

type Props = {
  text: string; // "\n" sets line breaks; choose them by phrase, never by auto-wrap
  preset: EntranceName;
  endFrame: number; // exit finishes here (relative to the enclosing Sequence)
  style?: React.CSSProperties;
};

const piece: React.CSSProperties = {display: 'inline-block', whiteSpace: 'pre'};

export const KineticText: React.FC<Props> = ({text, preset, endFrame, style}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {split, ...rest} = presets.entrances[preset];
  const mask = 'mask' in rest;
  const lines = splitLines(text, true);
  const count = split === 'line' ? lines.length
    : split === 'word' ? lines.flat().length
    : lines.flat().reduce((n, w) => n + w.units.length, 0);
  let next = 0;
  return (
    <div role="img" aria-label={text.replace(/\n/g, ' ')} style={{...style, ...exit(frame, endFrame, fps)}}>
      {lines.map((words, li) => (
        <div key={li} aria-hidden style={split === 'line' ? entrance(preset, frame, li, count, fps) : undefined}>
          {words.map((word, wi) => (
            <React.Fragment key={wi}>
              {wi > 0 ? ' ' : null}
              {/* The mask keeps room for descenders and accents, or the reveal clips them. */}
              <span style={{...piece, overflow: mask ? 'hidden' : undefined,
                padding: mask ? '0.2em 0.06em 0.18em' : undefined,
                margin: mask ? '-0.2em -0.06em -0.18em' : undefined, verticalAlign: 'top'}}>
                {split === 'word' ? (
                  <span style={{...piece, ...entrance(preset, frame, next++, count, fps)}}>{word.text}</span>
                ) : split === 'grapheme' ? (
                  word.units.map((u, ui) => (
                    <span key={ui} style={{...piece, ...entrance(preset, frame, next++, count, fps)}}>{u}</span>
                  ))
                ) : word.text}
              </span>
            </React.Fragment>
          ))}
        </div>
      ))}
    </div>
  );
};
