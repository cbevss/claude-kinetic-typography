import React from 'react';
import {Composition} from 'remotion';
import demo from './demo-props.json';
import {Spot, SpotProps} from './Spot';

export const Root: React.FC = () => (
  <Composition id="Spot" component={Spot} width={1920} height={1080} fps={30} durationInFrames={150}
    defaultProps={demo as SpotProps}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(props.headlineEnd, props.captions.durationInFrames)})} />
);
