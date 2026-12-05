import React, {useEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, IFrame, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type VibeProps = {page: string; audio: string | null};

// The built vibe-video page runs inside an iframe in render mode (?render=1: HUD hidden, no loop).
// Remotion owns time: every frame it calls window.vibe.setTime(frame / fps) and waits two paints before capturing.
export const VibePage: React.FC<VibeProps> = ({page, audio}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ref = useRef<HTMLIFrameElement>(null);
  const [loading] = useState(() => delayRender('vibe page'));
  const [ready, setReady] = useState(false);

  const onLoad = () => {
    const w = ref.current?.contentWindow as any;
    const wait = () => (w && w.vibe && w.vibe.ready ? (setReady(true), continueRender(loading)) : setTimeout(wait, 50));
    wait();
  };

  useEffect(() => {
    if (!ready) return;
    const handle = delayRender(`vibe frame ${frame}`);
    const w = ref.current!.contentWindow as any;
    w.vibe.setTime(frame / fps);
    w.requestAnimationFrame(() => w.requestAnimationFrame(() => continueRender(handle)));
  }, [frame, fps, ready]);

  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <IFrame ref={ref} src={staticFile(page) + '?render=1'} onLoad={onLoad} style={{width: '100%', height: '100%', border: 0}} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
