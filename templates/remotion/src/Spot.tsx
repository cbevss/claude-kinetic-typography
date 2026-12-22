import React from 'react';
import {fitText} from '@remotion/layout-utils';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import {FONT} from './kinetic/font';
import {KineticText} from './kinetic/KineticText';
import {TrackingSettle} from './kinetic/TrackingSettle';
import {useFontReady} from './kinetic/useFontReady';
import {CaptionPage, WordCaptions} from './kinetic/WordCaptions';
import {WeightSwell} from './kinetic/WeightSwell';

export type SpotProps = {
  brand: string;
  headline: string;
  headlineEnd: number;
  tag: string;
  captions: {durationInFrames: number; pages: CaptionPage[]};
  accent: string;
  ink: string;
  paper: string;
};

export const Spot: React.FC<SpotProps> = ({brand, headline, headlineEnd, tag, captions, accent, ink, paper}) => {
  const ready = useFontReady();
  const {width, height, durationInFrames} = useVideoConfig();
  if (!ready) return null;
  const safe = width * 0.05; // EBU R 95 graphics safe area; platform overlays need more on vertical video
  const side = Math.min(width, height); // type scales with the short side, so a portrait frame is not oversized
  const longest = headline.split('\n').reduce((a, b) => (b.length > a.length ? b : a));
  const size = Math.min(height * 0.16, fitText({
    text: longest, withinWidth: width - safe * 4, fontFamily: FONT, fontWeight: 800,
    validateFontIsLoaded: true,
  }).fontSize);
  const base: React.CSSProperties = {fontFamily: FONT, color: ink, textAlign: 'center', fontSynthesis: 'none'};
  return (
    <AbsoluteFill style={{backgroundColor: paper, justifyContent: 'center', alignItems: 'center'}}>
      <Sequence durationInFrames={headlineEnd}>
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
          <KineticText text={headline} preset="rise" endFrame={headlineEnd}
            style={{...base, fontSize: size, fontWeight: 800, lineHeight: 1.08}} />
        </AbsoluteFill>
      </Sequence>
      <Sequence durationInFrames={durationInFrames} layout="none">
        <WordCaptions pages={captions.pages} accent={accent}
          style={{...base, fontSize: side * 0.085, fontWeight: 700, padding: `0 ${safe}px`}} />
      </Sequence>
      <Sequence from={headlineEnd}>
        <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: height * 0.08}}>
          <TrackingSettle text={brand} frames={18}
            style={{...base, fontSize: side * 0.075, fontWeight: 800, color: accent}} />
          <WeightSwell text={tag} from={300} to={600} frames={[6, 30]}
            style={{...base, fontSize: side * 0.055}} />
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
