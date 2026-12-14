# Docs audit: North Pole Commando Force overlay

Read after `.factory/guides/docs-audit.md`. Adds to it; never relaxes it.

## In scope

| In scope | Checked against |
|---|---|
| `README.md` | `index.html` and `SPEC.md` on the default branch |
| `docs/brand-gag.md` | the brand code in `index.html`, once it exists |
| `CLAUDE.md`, `.factory-local/` | `factory.config.yml`, `tests/`, `.github/workflows/ci.yml` |
| `music/README.md` | `music/build.sh`, `music/tools/`, the `.ly` sources |

## Rotation

none

## Out of scope

- `SPEC.md`: the game is checked against it, never the other way round.
  Where the game has drifted from the spec, file a `docs-audit` issue for
  the owner.
- `music/build/`: generated.
- `docs/retro/`: records.

## Not findings

- Parts of `SPEC.md` the game does not implement yet.
- The studio's name spelled differently from one place to the next.

## Never

- Edit `SPEC.md` or anything under `music/build/`.
