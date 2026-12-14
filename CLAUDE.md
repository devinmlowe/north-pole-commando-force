# CLAUDE.md — NORTH POLE! COMMANDO FORCE

Project conventions for anyone (human or agent) working in this repo.

## Read order

1. `SPEC.md` — the contract. Do not re-litigate it. If something is ambiguous,
   pick a reading, proceed, and record the decision in SPEC.md in the same commit.
2. `docs/brand-gag.md` — the studio-name re-spelling gag. Port the algorithm verbatim.
3. `music/npcf-lilypond-toolchain-brief.md` — the decided music pipeline.
4. `../north-pole-commando-force-reference/` (private sibling clone) — canon:
   `analysis/vision-analysis.md` (roster/world), `research/rudolph-1964-sweep.md` §5
   (the 12 pixel-art rules), `research/rambo3-1989-sweep.md` §7 (15 mechanics rules),
   `messages/2026-12-14-thread.md` (jingle lyrics = composition brief).

## Hard constraints (violations are defects)

- The game is ONE `index.html`: hand-written vanilla JS, no build step, no libraries,
  no network calls at runtime. Must run by double-clicking (file://), offline.
- Clean-room parody only. Never copy any asset, frame, melody, or data from the 1964
  special, the 1949 song, RAMBO III, Kung Fury, or any other copyrighted source.
  Technique and era style, never likeness. Music is original; no quoted melodies.
- Never open or copy from the Dustin Simulator project (`~/src/dustin-simulator`).
  It is concept inspiration only (single HTML, brand gag).
- Honor 1989 Sega constraints in spirit: 8×8 tiles, 4 palettes × 15 colors,
  ~20 sprites per scanline, window-plane HUD, multi-sprite boss composites.
  Audio ceiling: YM2612 (6 FM voices, ch6 doubles as 8-bit PCM DAC) + SN76489
  (3 square + 1 noise).

## Working agreements

- One branch per milestone from `main` (`milestone/<n>-<name>`). Commit early and often;
  messages say what changed and why. The global commit-msg hook rejects internal task
  IDs and hostnames — keep messages clean.
- After each milestone push to both remotes: `origin` (Forgejo) and `github-archive` (GitHub).
- Keep SPEC.md current when a decision refines or deviates from it.

## Music (`music/`)

- LilyPond is the single source of truth. Parts live in `music/partials/*.ily`, one
  file per instrument, one variable per section. `npcf-theme.ly` assembles the full
  vocal jingle (real band); `npcf-cuts.ly` assembles the in-game cuts (intro, loop,
  stingers).
- Build everything with `music/build.sh` (LilyPond → PDF + MIDI, FluidSynth render,
  `tools/midi2notes.py` → `build/npcf-notes.json`). Tools: lilypond, fluidsynth,
  sox/afconvert, python3 stdlib. No npm packages.
- Each pitched staff in the cuts is monophonic except Guitar (power-chord dyads),
  because each staff maps to one chip channel. Keep it that way when editing.
- Do not hand-edit anything in `music/build/` — regenerate it.

## Game file layout (from milestone 2)

`index.html` sections in order, each with a banner comment: config/palettes, brand gag,
input, audio (PSG/FM sequencer + embedded note JSON), sprite tables, level data,
entities, scenes, main loop.

## The agent pipeline (GitHub)

Issues on GitHub are built by the fleet's scheduled tasks. This section
covers that route; the hard constraints above hold for it too.

- A pipeline change lands through a pull request on GitHub, squash-merged;
  its title, a Conventional Commit, becomes the commit (`pr-title`). Its
  branch is `claude/issue-<n>-<slug>`, not a milestone branch.
- Required checks: `agent-review`, `pr-title`. `test`
  (`.github/workflows/ci.yml`) runs too and joins them once it has gone
  green on `main`.
- Merge mode is `owner` (`factory.config.yml`): a session gets a pull
  request clean and ready, and the owner merges it. `.github/` always
  waits for the owner.
- `node --test "tests/*.test.mjs"` runs the tests (Node 22, standard
  library only). They hold the single-file, offline rule and skip until
  `index.html` exists.
- A cloud session has no private reference repository and no LilyPond or
  FluidSynth. Work that needs either is parked for the owner.

## Fleet factory

This project takes its agent pipeline from the factory, the git submodule
`.factory/` (devinmlowe/cloud-factory), pinned to one commit. The fleet's
scheduled tasks reach this project through the factory's `guides/run.md`.
Before any pipeline task, run `git submodule update --init .factory` and
read `.factory/FLEET.md`: it holds the rules every project shares and the read
order (factory guide, then `.factory-local/` overlay, then this file).
This file and the overlays may add restrictions, never relax the factory's.

- Project settings for the pipeline: `factory.config.yml`.
- Project-only rules and learnings: `.factory-local/`.
- Never edit `.factory/` here. A factory change is a pull request to
  cloud-factory; it reaches this project through a `chore: bump factory`
  pull request.
- Files under `.github/` that start with "Synced from cloud-factory" are
  written by `node .factory/tools/sync.mjs`. Change them in the factory.
