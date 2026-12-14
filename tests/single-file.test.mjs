// SPEC.md, section 2: the whole game ships as one index.html that runs
// offline, with no build step, no dependencies and no network. This test
// holds that line. Until index.html exists it has nothing to check.
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import assert from 'node:assert/strict';

const file = path.resolve(import.meta.dirname, '..', 'index.html');
const skip = fs.existsSync(file) ? false : 'index.html does not exist yet';
const html = skip ? '' : fs.readFileSync(file, 'utf8');

test('index.html loads nothing from outside itself', { skip }, () => {
  const refs = [...html.matchAll(/<[^>]+\s(?:src|href|action|poster)\s*=\s*["']?([^"'\s>]+)/gi)]
    .map((m) => m[1])
    .filter((v) => !v.startsWith('data:') && !v.startsWith('#'));
  assert.deepEqual(refs, [], 'every src and href must be a data: URI or a #fragment');
  assert.doesNotMatch(html, /@import\b|url\(\s*["']?(?!data:|#)/i, 'CSS must not load outside files');
});

test('index.html makes no network calls', { skip }, () => {
  for (const api of ['fetch(', 'XMLHttpRequest', 'WebSocket', 'EventSource', 'sendBeacon', 'importScripts(']) {
    assert.ok(!html.includes(api), `${api} is not allowed: the game runs offline`);
  }
  assert.doesNotMatch(html, /\bimport\s*\(|\bimport\s[^;]*\sfrom\s/, 'no module imports: one classic script');
});
