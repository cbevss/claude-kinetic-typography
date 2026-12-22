import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';

/**
 * Variable-font weight animation without reflow. A heavier weight is wider, so an
 * invisible copy at the heaviest weight reserves the space in the same grid cell.
 */
export const WeightSwell: React.FC<{text: string; from: number; to: number; frames: [number, number];
  style?: React.CSSProperties}> = ({text, from, to, frames, style}) => {
  const frame = useCurrentFrame();
  const weight = interpolate(frame, frames, [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cell: React.CSSProperties = {gridArea: '1 / 1', textAlign: 'center', whiteSpace: 'pre'};
  return (
    <span style={{display: 'inline-grid', ...style}}>
      <span aria-hidden style={{...cell, visibility: 'hidden', fontWeight: Math.max(from, to)}}>{text}</span>
      <span style={{...cell, fontWeight: weight}}>{text}</span>
    </span>
  );
};
