import {Config} from '@remotion/cli/config';

// Final-quality defaults for `npx remotion render`. Draft renders: add --crf=23 --x264-preset=veryfast --image-format=jpeg.
Config.setChromiumOpenGlRenderer('angle'); // GPU WebGL (Windows: Direct3D 11 through ANGLE; use 'angle-egl' on Linux with a GPU)
Config.setVideoImageFormat('png');         // lossless frames, no JPEG blocking before the encoder
Config.setCodec('h264');
Config.setCrf(14);                         // visually lossless for a 1080p master; social apps re-encode anyway
Config.setX264Preset('slow');
Config.setPixelFormat('yuv420p');          // plays everywhere (TikTok, Reels, Shorts, phones)
Config.setColorSpace('bt709');             // tag the file so players do not shift colours
Config.setConcurrency(2);                  // each tab holds its own WebGL context; 4 GB of VRAM fits about two at 2x supersampling
Config.setDelayRenderTimeoutInMilliseconds(60000);
