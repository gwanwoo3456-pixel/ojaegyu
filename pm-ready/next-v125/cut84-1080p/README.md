# Cut 84 replacement — staged only

User-requested original game cinematic from authorized Grok workflow, genuine generated source. Original H.264 video 1920×1088, 24 fps, 145 frames and 6.041667 seconds. Final crop is 4 pixels from top/bottom, no scale, H.264 1920×1080, 24 fps, 145 frames. Audio and attached artwork removed: no speech/music, existing game sound remains. SSIM 0.990186 against original crop.

Reassemble the **exact high-quality video** (no recompression):

```sh
cat cut84-1080p.mp4.part?? > cut84-1080p.mp4
sha256sum cut84-1080p.mp4 cut84-1080p.webp
```

Expected MP4 17,287,972 bytes SHA256 524d1fbee4a4de78a3f23ec3ecdb015f2bfe40fb4824e6869f7adb5a6438150b. Poster 558,256 bytes SHA256 9eb599dee8b7358f856f6f8090bfbd5d30291a6fdd0e59cc908d133f8cee3fbd. See integrity.json for all ordered parts, byte counts and hashes. No main, art, board or game source has been changed by this staged delivery. Official integrator performs final asset replacement after verification.
