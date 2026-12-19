import React, {useEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, IFrame, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type VibeProps = {page: string; audio: string | null; ss?: number; mb?: number; query?: string};

// The built vibe-video page runs inside an iframe in render mode (?render=1: HUD hidden, no loop).
// Remotion owns time: every frame it calls window.vibe.setTime(frame / fps) and waits two paints before capturing.
// Prints the WebGL renderer once per tab: "SwiftShader" / "Basic Render" means CPU rendering (slow, use --gl=angle on a GPU machine).
const logGpu = (w: any) => {
  const gl = w.document.querySelector('canvas')?.getContext('webgl2'), ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
  console.log('[vibe] WebGL renderer: ' + (gl ? (ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)) : 'none'));
};

export const VibePage: React.FC<VibeProps> = ({page, audio, ss = 1, mb = 1, query = ''}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ref = useRef<HTMLIFrameElement>(null);
  const [loading] = useState(() => delayRender('vibe page'));
  const [ready, setReady] = useState(false);

  const onLoad = () => {
    const w = ref.current?.contentWindow as any;
    w?.addEventListener('error', (e: any) => cancelRender(new Error('page error in the clip: ' + (e.message || e))));
    const wait = () => (w && w.vibe && w.vibe.ready ? (logGpu(w), setReady(true), continueRender(loading)) : setTimeout(wait, 50));
    wait();
  };

  useEffect(() => {
    if (!ready) return;
    const handle = delayRender(`vibe frame ${frame}`);
    const w = ref.current!.contentWindow as any;
    try {
      w.vibe.setTime(frame / fps);
      w.requestAnimationFrame(() => w.requestAnimationFrame(() => {
        if (w.vibe.contextLost || w.document.querySelector('canvas')?.getContext('webgl2')?.isContextLost()) {
          cancelRender(new Error('WebGL context lost at frame ' + frame));
          return;
        }
        continueRender(handle);
      }));
    } catch (error) {
      cancelRender(error as Error);
    }
  }, [frame, fps, ready]);

  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <IFrame ref={ref} src={staticFile(page) + `?render=1&ss=${ss}${mb > 1 ? `&mb=${mb}&shutter=${0.5 / fps}` : ''}${query ? '&' + query : ''}`} onLoad={onLoad} style={{width: '100%', height: '100%', border: 0}} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
