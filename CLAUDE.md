# Working in North Pole Commando Force

`SPEC.md` is the contract for the game; `README.md` says what it is. This
file covers how a change gets to `main`.

## How a change lands

- Through a pull request, squash-merged; its title, a Conventional Commit,
  becomes the commit (`pr-title`).
- Required checks: `agent-review`, `pr-title`. `test`
  (`.github/workflows/ci.yml`) runs too and joins them once it has gone
  green on `main`.
- Merge mode is `owner` (`factory.config.yml`): a session gets a pull
  request clean and ready, and the owner merges it. `SPEC.md` and
  `.github/` always wait for the owner.

## Build, run, test

- There is nothing to install or build. Open `index.html` in a browser.
- `node --test "tests/*.test.mjs"` runs the tests (Node 22, standard
  library only). They hold the single-file, offline rule and skip until
  `index.html` exists.

## Rules for changes here

- The whole game is one `index.html`: no library, no build step, no
  second shipped file, no network call at runtime (`SPEC.md`, section 2).
- The spec decides. Where an issue disagrees with `SPEC.md`, the owner
  settles it; a session does not change the spec.
- No Dustin Simulator code or art, and no copyrighted source material:
  that stays in the private reference repository.
- `music/` is the composer's workbench.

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
