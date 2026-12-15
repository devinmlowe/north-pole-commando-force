// The Mega Drive cast sprites in assets-src/sprites/ (SPEC.md, sections 1 and 7):
// every character walks in 8 directions inside the Mega Drive limits, and the
// committed sprite data is exactly what the sources in assets-src/sprites/src build.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';

const root = path.resolve(import.meta.dirname, '..', 'assets-src', 'sprites');
const data = JSON.parse(fs.readFileSync(path.join(root, 'megadrive-sprites.json'), 'utf8'));
const CAST = ['rudolph', 'yukon', 'hermey', 'santa', 'rogue_elf', 'toy_soldier', 'bumble'];
const FACINGS = ['s', 'se', 'e', 'ne', 'n']; // sw, w and nw are mirrors of se, e and ne

test('palettes are Mega Drive 9-bit, 15 colours each', () => {
  for (const [name, pal] of Object.entries(data.palettes)) {
    const entries = pal.split(' ');
    assert.equal(entries.length, 15, name);
    for (const e of entries) assert.match(e, /^[0-7]{3}$/, `${name}: ${e}`);
  }
  // the engine draws its pines and trunks with these hero slots
  const hero = data.palettes.hero.split(' ');
  assert.equal(hero[6], '210'); assert.equal(hero[12], '121');
});

test('every character has a 4-frame walk in every drawn facing', () => {
  const names = new Set(data.sprites.map((s) => s.name));
  for (const ch of CAST) for (const d of FACINGS) assert.ok(names.has(`${ch}_walk_${d}`), `${ch}_walk_${d}`);
  assert.equal(data.sprites.length, CAST.length * FACINGS.length);
});

test('frames fit their size, use their palette and stay on 8-pixel cells', () => {
  for (const s of data.sprites) {
    assert.ok(s.pal in data.palettes, s.name);
    assert.equal(s.w % 8, 0, s.name); assert.equal(s.h % 8, 0, s.name);
    assert.equal(s.frames.length, 4, s.name);
    for (const f of s.frames) {
      assert.equal(f.length, s.h, s.name);
      for (const row of f) { assert.equal(row.length, s.w, s.name); assert.match(row, /^[.1-9a-f]+$/, s.name); }
    }
  }
});

const python = spawnSync('python3', ['--version']).status === 0;
test('the committed data is what the sources build', { skip: python ? false : 'python3 is not installed' }, () => {
  const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'npcf-sprites-')), 'built.json');
  const run = spawnSync('python3', [path.join(root, 'src', 'build.py'), '--json', out], { encoding: 'utf8' });
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(JSON.parse(fs.readFileSync(out, 'utf8')), data);
});
