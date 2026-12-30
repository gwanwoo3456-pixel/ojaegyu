// pilot/envfx.mjs
// Independent pure functions for environmental animation parameters.
// Matches existing play.html behavior: SEA() 6-frame sea, T.wa 4-frame water,
// torch/lamp sin-based flicker. No rendering, no side effects, no allocations in hot path.

const SEA_FRAMES = 6;
const WA_FRAMES = 4;
const TORCH_FREQ = 13;
const LAMP_FREQ = 3;

/** Clamp number to [min, max]. */
function clamp(n, min, max) {
  return n < min ? min : n > max ? max : n;
}

/** Safe positive frame index from time + seed. */
function frameIndex(time, seed, frames) {
  if (!Number.isFinite(time) || !Number.isFinite(seed) || !Number.isFinite(frames) || frames < 1) return 0;
  const t = Math.max(0, time);
  const s = Math.abs(seed | 0);
  const f = frames | 0;
  return ((s + (t * 1.3) | 0) % f + f) % f;
}

/** Sea tile frame (matches SEA() usage: (h + (T0*1.3|0)) % 6). */
export function seaFrame(time, x, y) {
  const seed = ((x | 0) * 7 + (y | 0) * 11) | 0;
  return frameIndex(time, seed, SEA_FRAMES);
}

/** Water tile frame (T.wa style: 4 frames, slightly different speed). */
export function waterFrame(time, x, y) {
  const seed = ((x | 0) * 3 + (y | 0) * 5) | 0;
  return frameIndex(time * 1.15, seed, WA_FRAMES);
}

/** Torch flame intensity 0..1 and vertical offset (sin-based, matches existing). */
export function torchFlame(time, x, y) {
  if (!Number.isFinite(time) || !Number.isFinite(x) || !Number.isFinite(y)) return { intensity: 0.5, offset: 0 };
  const phase = time * TORCH_FREQ + (x * 7);
  const s = Math.sin(phase);
  const intensity = 0.65 + s * 0.35; // 0.3 .. 1.0
  const offset = s * 2;              // -2 .. 2 (pixels-ish)
  return { intensity, offset };
}

/** Lamp glow strength 0..1. */
export function lampGlow(time, x, y) {
  if (!Number.isFinite(time) || !Number.isFinite(x) || !Number.isFinite(y)) return 0.4;
  const phase = time * LAMP_FREQ + (y * 3);
  return 0.55 + Math.sin(phase) * 0.25; // 0.3 .. 0.8
}

/** Combined query for one object. No intermediate objects beyond return. */
export function envParams(kind, time, x, y) {
  switch (kind) {
    case 'sea': return { frame: seaFrame(time, x, y) };
    case 'water': return { frame: waterFrame(time, x, y) };
    case 'torch': return torchFlame(time, x, y);
    case 'lamp': return { glow: lampGlow(time, x, y) };
    default: return { frame: 0 };
  }
}
