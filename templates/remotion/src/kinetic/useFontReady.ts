import {useEffect, useState} from 'react';
import {cancelRender, useDelayRender} from 'remotion';
import {fontReady} from './font';

/** True once the font is usable. Measure text only after this. */
export const useFontReady = (): boolean => {
  const {delayRender, continueRender} = useDelayRender();
  const [handle] = useState(() => delayRender('waiting for font'));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    fontReady.then(() => setReady(true)).catch(cancelRender);
  }, []);
  useEffect(() => {
    if (ready) continueRender(handle);
  }, [ready, handle, continueRender]);
  return ready;
};
