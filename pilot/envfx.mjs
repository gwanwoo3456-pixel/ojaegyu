// pilot/envfx.mjs
// Independent pure functions for environmental animation parameters.
// Approximate match to play.html: SEA() 6-frame sea (~T0*1.3), T.wa 4-frame water,
// torch/lamp sin flicker. Seed and speed are NOT bit-identical to current game
// (game uses specific h=((i*7+j*11+(i*j))%8)+8)%8 and exact T0 multipliers).
// Compatibility proposal: call these with game's T0 and tile x/y; adjust seed
// formula later if exact match is required.
//
// Hot path: use the number-returning functions (seaFrame, waterFrame, torchIntensity,
// torchOffset, lampGlow). They allocate nothing.
// Convenience object APIs (torchFlame, envParams) allocate a small object per call
// and are for non-hot use or tests.

const SEA_FRAMES = 6;
const WA_FRAMES = 4;
const TORCH_FREQ = 13;
const LAMP_FREQ = 3;
const TAU = Math.PI * 2;

function isValidCoord(n) {
  return Number.isFinite(n) && Math.abs(n) < 1e9;
}

function safeTime(t) {
  if (!Number.isFinite(t)) return 0;
  return t < 0 ? 0 : t;
}

/** Reduce large phase to [0, TAU) to avoid sin/cos overflow/NaN. */
function phase(t, freq, offset) {
  const p = t * freq + offset;
  if (!Number.isFinite(p)) return 0;
  return ((p % TAU) + TAU) % TAU;
}

function frameIndex(time, seed, frames) {
  if (!Number.isFinite(seed) || !Number.isFinite(frames) || frames < 1) return 0;
  const t = safeTime(time);
  const s = Math.abs(seed | 0);
  const f = frames | 0;
  return ((s + (t * 1.3) | 0) % f + f) % f;
}

/** Sea tile frame. Returns number in [0, 5]. */
export function seaFrame(time, x, y) {
  if (!isValidCoord(x) || !isValidCoord(y)) return 0;
  const seed = ((x | 0) * 7 + (y | 0) * 11) | 0;
  return frameIndex(time, seed, SEA_FRAMES);
}

/** Water tile frame. Returns number in [0, 3]. */
export function waterFrame(time, x, y) {
  if (!isValidCoord(x) || !isValidCoord(y)) return 0;
  const seed = ((x | 0) * 3 + (y | 0) * 5) | 0;
  return frameIndex(time * 1.15, seed, WA_FRAMES);
}

/** Torch intensity 0.3..1.0. Number, no allocation. */
export function torchIntensity(time, x, y) {
  if (!Number.isFinite(time) || !isValidCoord(x) || !isValidCoord(y)) return 0.5;
  const p = phase(safeTime(time), TORCH_FREQ, x * 7);
  const s = Math.sin(p);
  return 0.65 + s * 0.35;
}

/** Torch vertical offset -2..2. Number, no allocation. */
export function torchOffset(time, x, y) {
  if (!Number.isFinite(time) || !isValidCoord(x) || !isValidCoord(y)) return 0;
  const p = phase(safeTime(time), TORCH_FREQ, x * 7);
  return Math.sin(p) * 2;
}

/** Convenience object API (allocates). Prefer torchIntensity/torchOffset on hot path. */
export function torchFlame(time, x, y) {
  return {
    intensity: torchIntensity(time, x, y),
    offset: torchOffset(time, x, y)
  };
}

/** Lamp glow 0.3..0.8. Number, no allocation. */
export function lampGlow(time, x, y) {
  if (!Number.isFinite(time) || !isValidCoord(x) || !isValidCoord(y)) return 0.4;
  const p = phase(safeTime(time), LAMP_FREQ, y * 3);
  return 0.55 + Math.sin(p) * 0.25;
}

/** Convenience object API (allocates). For non-hot use. */
export function envParams(kind, time, x, y) {
  switch (kind) {
    case 'sea': return { frame: seaFrame(time, x, y) };
    case 'water': return { frame: waterFrame(time, x, y) };
    case 'torch': return torchFlame(time, x, y);
    case 'lamp': return { glow: lampGlow(time, x, y) };
    default: return { frame: 0 };
  }
}
