# Work: North Pole Commando Force overlay

Read after `.factory/guides/work.md`. Adds to it; never relaxes it.
`CLAUDE.md` holds how to run, test and title.

## Read first

- `SPEC.md`: it is the contract for the game. The sections the issue
  touches, and always section 2 (one HTML file) and section 8 (non-goals).
- For anything that shows the studio's name, `docs/brand-gag.md`.
- For music or sound, `SPEC.md` section 6 and `music/`.

## Build

- The whole game is `index.html`: all code, data and assets in that file,
  no build step, no dependency, no network call (`SPEC.md`, section 2).
- A change to how the game behaves comes with a test under `tests/` that
  `commands.test` runs. Tests use Node's standard library only.
- Where an issue and `SPEC.md` disagree, build nothing on the difference:
  park the issue for the owner and say which lines differ.

## Never

- Add a library, a build step, a second shipped file or a runtime network
  call.
- Reuse Dustin Simulator's code or art. The single-file idea and the brand
  gag come across; nothing else does (`SPEC.md`, section 8).
- Let the studio's name land on the real knife company's spelling
  (`docs/brand-gag.md`, `NEVER`).
- Put copyrighted source material in this repository: the reference
  transcript, images, lyrics and research stay in the private reference
  repository.
- Change `SPEC.md`. A change to the spec is the owner's.
