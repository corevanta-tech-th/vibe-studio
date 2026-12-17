import {Config} from '@remotion/cli/config';

// Final-quality defaults for `npx remotion render`. Draft renders: add --crf=23 --x264-preset=veryfast --jpeg-quality=90.
// scripts/render.py also sets --concurrency (auto) and, with --browser / --gl, the browser and WebGL backend.
Config.setChromiumOpenGlRenderer('angle'); // GPU WebGL (Windows: Direct3D 11 through ANGLE; use 'angle-egl' on Linux with a GPU)
Config.setVideoImageFormat('jpeg');        // only used when Chrome can't hand Remotion raw frames (its own browser does, so nothing is encoded);
Config.setJpegQuality(100);                // q100 is ~25% faster than PNG there and measures 49 dB PSNR against it after H.264: no visible change
Config.setCodec('h264');
Config.setCrf(14);                         // visually lossless for a 1080p master; social apps re-encode anyway
Config.setX264Preset('medium');            // ~30% less encoder CPU than 'slow' at the same CRF (SSIM 0.9966 vs 0.9967, file ~2% larger)
Config.setPixelFormat('yuv420p');          // plays everywhere (TikTok, Reels, Shorts, phones)
Config.setColorSpace('bt709');             // tag the file so players do not shift colours
Config.setConcurrency(2);                  // each tab holds its own WebGL context (~0.5 GB of VRAM at 2x supersampling); render.py picks more on bigger machines
Config.setDelayRenderTimeoutInMilliseconds(60000);
