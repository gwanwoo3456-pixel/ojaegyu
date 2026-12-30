// pilot/envfx.test.mjs
import { seaFrame, waterFrame, torchIntensity, torchOffset, torchFlame, lampGlow, envParams } from './envfx.mjs';
import { test } from 'node:test';
import assert from 'node:assert/strict';

test('determinism: same seed/time produces identical results', () => {
  const t = 12.34;
  const x = 100.7;
  const y = 50.2;
  assert.strictEqual(seaFrame(t, x, y), seaFrame(t, x, y));
  assert.strictEqual(waterFrame(t, x, y), waterFrame(t, x, y));
  assert.strictEqual(torchIntensity(t, x, y), torchIntensity(t, x, y));
  assert.strictEqual(torchOffset(t, x, y), torchOffset(t, x, y));
  assert.strictEqual(lampGlow(t, x, y), lampGlow(t, x, y));
});

test('frame range and loop boundary', () => {
  for (let i = 0; i < 100; i++) {
    const f = seaFrame(i * 0.7, i, i * 2);
    assert.ok(f >= 0 && f < 6, `sea frame out of range: ${f}`);
    const w = waterFrame(i * 0.7, i, i * 2);
    assert.ok(w >= 0 && w < 4, `water frame out of range: ${w}`);
  }
  assert.ok(seaFrame(1e9, 1, 1) >= 0 && seaFrame(1e9, 1, 1) < 6);
});

test('defense: negative / non-finite inputs', () => {
  assert.strictEqual(seaFrame(-10, 5, 5), seaFrame(0, 5, 5));
  assert.strictEqual(seaFrame(NaN, 1, 1), 0);
  assert.strictEqual(seaFrame(10, Infinity, 1), 0);
  assert.strictEqual(torchIntensity(NaN, 1, 1), 0.5);
  assert.strictEqual(lampGlow(-1, NaN, 2), 0.4);
});

test('regression: invalid coordinates (seaFrame Infinity)', () => {
  assert.strictEqual(seaFrame(1, Infinity, 2), 0);
  assert.strictEqual(seaFrame(1, 2, Infinity), 0);
  assert.strictEqual(seaFrame(1, -Infinity, 2), 0);
});

test('regression: large time does not produce NaN', () => {
  const big = Number.MAX_VALUE;
  const ti = torchIntensity(big, 2, 3);
  const to = torchOffset(big, 2, 3);
  const lg = lampGlow(big, 2, 3);
  assert.ok(Number.isFinite(ti), `intensity not finite: ${ti}`);
  assert.ok(Number.isFinite(to), `offset not finite: ${to}`);
  assert.ok(Number.isFinite(lg), `glow not finite: ${lg}`);
  assert.ok(ti >= 0.3 && ti <= 1.0);
  assert.ok(to >= -2 && to <= 2);
  assert.ok(lg >= 0.3 && lg <= 0.8);
});

test('regression: negative time consistent with zero', () => {
  assert.strictEqual(torchIntensity(-1, 3, 4), torchIntensity(0, 3, 4));
  assert.strictEqual(torchOffset(-1, 3, 4), torchOffset(0, 3, 4));
  assert.strictEqual(lampGlow(-5, 1, 1), lampGlow(0, 1, 1));
  assert.strictEqual(seaFrame(-3, 1, 1), seaFrame(0, 1, 1));
});

test('multi-object: no crash, consistent for many calls', () => {
  const results = [];
  for (let i = 0; i < 500; i++) {
    const t = 5 + i * 0.01;
    results.push(seaFrame(t, i % 20, i % 15));
    results.push(waterFrame(t, i % 20, i % 15));
    results.push(torchIntensity(t, i % 20, i % 15));
    results.push(lampGlow(t, i % 20, i % 15));
  }
  assert.strictEqual(results.length, 2000);
  assert.strictEqual(seaFrame(5, 0, 0), results[0]);
});

test('envParams and torchFlame still work (convenience)', () => {
  const tf = torchFlame(1, 1, 1);
  assert.ok(typeof tf.intensity === 'number');
  assert.ok(typeof tf.offset === 'number');
  assert.ok(typeof envParams('sea', 1, 1, 1).frame === 'number');
  assert.ok(typeof envParams('torch', 1, 1, 1).intensity === 'number');
  assert.ok(typeof envParams('lamp', 1, 1, 1).glow === 'number');
  assert.strictEqual(envParams('unknown', 1, 1, 1).frame, 0);
});

test('performance: hot path numbers, many calls', () => {
  const start = performance.now();
  let sum = 0;
  for (let i = 0; i < 10000; i++) {
    sum += seaFrame(i * 0.01, i % 50, i % 30);
    sum += torchIntensity(i * 0.01, i % 50, i % 30);
    sum += lampGlow(i * 0.01, i % 50, i % 30);
  }
  const elapsed = performance.now() - start;
  assert.ok(elapsed < 50, `hot path too slow: ${elapsed.toFixed(2)}ms for 30k calls`);
  assert.ok(Number.isFinite(sum));
});
