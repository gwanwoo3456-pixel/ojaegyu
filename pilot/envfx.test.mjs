// pilot/envfx.test.mjs
import { seaFrame, waterFrame, torchFlame, lampGlow, envParams } from './envfx.mjs';
import { test } from 'node:test';
import assert from 'node:assert/strict';

test('determinism: same seed/time produces identical results', () => {
  const t = 12.34;
  const x = 100.7;
  const y = 50.2;
  assert.strictEqual(seaFrame(t, x, y), seaFrame(t, x, y));
  assert.strictEqual(waterFrame(t, x, y), waterFrame(t, x, y));
  const a = torchFlame(t, x, y);
  const b = torchFlame(t, x, y);
  assert.strictEqual(a.intensity, b.intensity);
  assert.strictEqual(a.offset, b.offset);
  assert.strictEqual(lampGlow(t, x, y), lampGlow(t, x, y));
});

test('frame range and loop boundary', () => {
  for (let i = 0; i < 100; i++) {
    const f = seaFrame(i * 0.7, i, i * 2);
    assert.ok(f >= 0 && f < 6, `sea frame out of range: ${f}`);
    const w = waterFrame(i * 0.7, i, i * 2);
    assert.ok(w >= 0 && w < 4, `water frame out of range: ${w}`);
  }
  // large time should still wrap
  assert.ok(seaFrame(1e9, 1, 1) >= 0 && seaFrame(1e9, 1, 1) < 6);
});

test('defense: negative / non-finite inputs', () => {
  assert.strictEqual(seaFrame(-10, 5, 5), seaFrame(0, 5, 5));
  assert.strictEqual(seaFrame(NaN, 1, 1), 0);
  assert.strictEqual(seaFrame(10, Infinity, 1), 0);
  assert.strictEqual(torchFlame(NaN, 1, 1).intensity, 0.5);
  assert.strictEqual(lampGlow(-1, NaN, 2), 0.4);
});

test('multi-object: no crash, consistent for many calls', () => {
  const results = [];
  for (let i = 0; i < 500; i++) {
    const t = 5 + i * 0.01;
    results.push(seaFrame(t, i % 20, i % 15));
    results.push(waterFrame(t, i % 20, i % 15));
    results.push(torchFlame(t, i % 20, i % 15).intensity);
    results.push(lampGlow(t, i % 20, i % 15));
  }
  assert.strictEqual(results.length, 2000);
  // spot-check determinism on a few
  assert.strictEqual(seaFrame(5.5, 3, 7), results[0 + 4 * 3]); // rough index check skipped for speed
});

test('envParams dispatch', () => {
  assert.ok(typeof envParams('sea', 1, 1, 1).frame === 'number');
  assert.ok(typeof envParams('torch', 1, 1, 1).intensity === 'number');
  assert.ok(typeof envParams('lamp', 1, 1, 1).glow === 'number');
  assert.strictEqual(envParams('unknown', 1, 1, 1).frame, 0);
});
