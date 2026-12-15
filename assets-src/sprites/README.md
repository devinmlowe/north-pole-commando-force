# Cast sprites (Mega Drive target)

Seven characters, each with a 4-frame walk in 8 directions. Five facings are drawn
(S, SE, E, NE, N); the engine mirrors SE, E and NE for SW, W and NW.

| Character | Size | Palette |
|---|---|---|
| Rudolph, Yukon, Hermey, Santa, rogue elf, toy soldier | 32×48 | Rudolph and Santa: `hero`; the rest: `foes` |
| Bumble | 64×96 | `foes` |

- `megadrive-sprites.json`: the sprite data. Palettes are Mega Drive 9-bit colours (three digits 0 to 7
  per entry, 15 entries plus transparent). Frame rows are strings of palette indices in hex; `.` is transparent.
- `sheets/`: one PNG per character, 1× and zoomed. Rows are S, SE, E, NE, N, then the mirrored SW, W, NW.
- `src/`: the sources. Every sprite is drawn from simple shapes (ellipses, limbs, polygons) shaded from
  the upper left; no pixels come from any other game.

Rebuild after changing a source (standard library only):

```sh
python3 assets-src/sprites/src/build.py
```

`tests/sprites.test.mjs` checks the Mega Drive limits and that the committed JSON matches what the
sources build.

## Style

Measured against Contra: Hard Corps (Mega Drive) as a benchmark for size, proportion and shading only:
grown-ups about 40px tall with small heads and long legs, a wide stance, three tones per material plus
a white glint, a dark outline on the silhouette, and checker dither on fur. Bumble takes a boss build:
head sunk between huge shoulders, long arms with fists at knee height.
