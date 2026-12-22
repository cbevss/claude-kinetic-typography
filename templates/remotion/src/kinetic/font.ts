// Load the variable font through @remotion/fonts so no frame renders in a fallback face.
import {loadFont} from '@remotion/fonts';
import interLatin from '@fontsource-variable/inter/files/inter-latin-wght-normal.woff2';

export const FONT = 'Inter Variable';
export const fontReady = loadFont({family: FONT, url: interLatin, weight: '100 900', format: 'woff2'});
