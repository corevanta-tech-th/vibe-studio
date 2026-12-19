import React from 'react';
import {Composition, staticFile} from 'remotion';
import {VibePage, VibeProps} from './VibePage';

// public/vibe.json is written by prepare.py: {"page": "page.html", "duration": 20, "fps": 30, "audio": "audio.wav" | null, "width": 1080, "height": 1920, "ss": 2, "mb": 1}
export const Root: React.FC = () => (
  <Composition
    id="Vibe"
    component={VibePage}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={600}
    defaultProps={{page: 'page.html', audio: null, ss: 1, mb: 1} as VibeProps}
    calculateMetadata={async () => {
      const cfg = await fetch(staticFile('vibe.json')).then((r) => r.json());
      return {width: cfg.width ?? 1080, height: cfg.height ?? 1920, fps: cfg.fps, durationInFrames: Math.round(cfg.duration * cfg.fps), props: {page: cfg.page, audio: cfg.audio, ss: cfg.ss ?? 1, mb: cfg.mb ?? 1, query: cfg.query ?? ''}};
    }}
  />
);
