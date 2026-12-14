# Review guidelines for North Pole Commando Force

The agent reviewer (`.github/scripts/agent-review.mjs`, shared from the
factory) reads this file from the default branch on every pull request. It
is the project's part of the review: keep it short, it is sent every time.
A pull request cannot change it for its own review.

## What the project is

A run-and-gun browser game that ships as one `index.html`: hand-written
vanilla JavaScript, canvas 2D, Web Audio, no build step, no dependencies,
no network. `SPEC.md` is the contract the game is built against.
`tests/` holds the tests (`node --test "tests/*.test.mjs"`, standard
library only).

## Blockers

Report these as blockers when you can point at the lines:

- The game would no longer open and play from `index.html` on disk.
- A library, a build step, a second shipped file, or a runtime network
  call (`SPEC.md`, sections 2 and 8).
- **Secrets or endpoints in the repo.** Tokens, keys, hostnames, IP
  addresses or personal paths. Placeholders are fine.
- Code or art taken from Dustin Simulator, or copyrighted source material
  (reference images, transcripts, lyrics) added to this repository.
- The studio's name able to land on the real knife company's spelling
  (`docs/brand-gag.md`).
- A change that contradicts `SPEC.md`.

## Concerns

- Behaviour changes without a test.
- `README.md` or `docs/` left out of step with a change they describe.

## Not findings

- The studio's name spelled differently in different places: that is the
  gag.
- Parody toy-packaging text ("©1984", "AGES 4 AND UP", prices).
- One long `index.html` with a single classic `<script>`.
