# NORTH POLE! COMMANDO FORCE — Game Specification

> **One line:** *Rambo 3* (Sega, 1989) as a Nintendo Entertainment System
> (NES)-era licensed game of a 1984 Rankin/Bass-style toy line nobody remembers —
> because it never existed. Rudolph is the commando. Christmas is at stake.

This spec is the contract for the game's implementation. Claude Code generates
the engine and assets against this document. Raw source material lives in the
**private reference repo**: `north-pole-commando-force-reference` — the thread
transcript, the nine parody images, per-image vision analysis
(`analysis/vision-analysis.md`), and the completed research sweeps
(`research/source-sweep.md` + `rudolph-1964-sweep.md` + `rambo3-1989-sweep.md`).
The music toolchain decision is in this repo at
`music/npcf-lilypond-toolchain-brief.md`.

**Engine (SPEC standing rule, defaulted 2026-12-14 — Devin can override):** hand-written vanilla JavaScript engine
in the single HTML file — no Phaser or other libraries, even though the source
sweep recommended Phaser. Honor the 1989 Sega VDP ruleset in spirit: 8×8-tile
thinking, 4 palettes × 15 colors, ~20 sprites per scanline restraint, fixed
window-plane for HUD strips, multi-sprite composites for bosses.

---

## 1. Concept

Rankin/Bass stop-motion holiday characters dropped into a gritty 1980s
action-movie world. The game presents itself as the NES/Super Nintendo
Entertainment System (SNES)-era licensed tie-in
to the fictional **"NORTH POLE COMMANDO FORCE"** toy line from
"<studio> Toys" — a randomized near-miss of "Rankin/Bass" that re-rolls every
game entry and never renders the real string (see §5 + `docs/brand-gag.md`) —
blister-card menus, "$4.99", "AGES 4 AND UP",
"BATTERIES NOT INCLUDED", "EACH SOLD SEPARATELY", "©1984" everywhere. The joke
is played completely straight.

**Premise:** They wouldn't let Rudolph join in any reindeer game. Now the giant
Bumble has burst through the gates of Fort North Pole, the workshop is
occupied, and Christmas needs saving **by any force**.

**Reference points:** *Rambo 3* (Sega Genesis, 1989) — run-and-gun pacing,
jungle-to-fortress escalation, explosive set pieces; Rankin/Bass *Rudolph the
Red-Nosed Reindeer* (1964) — characters, felt/puppet texture, sincerity;
*Kung Fury* (2015) — synth-rock energy for the theme music; the "Dustin
Simulator" — single-HTML architecture and the developer-name gag (concept only;
**no asset reuse**).

## 2. Architecture — single HTML file

The entire game ships as **one `index.html`** that runs offline in a modern
browser, exactly one file opened from disk or served statically.

- **No build step, no dependencies, no network.** All code, data, and assets
  live in the file.
- **Audio:** Web Audio API, synthesized/sequenced in code (see §6). No audio
  files.
- **Graphics:** `<canvas>` 2D. Sprites are either procedural or embedded as
  data-URIs generated from the pixel-art source; the game engine must be
  **designed for this game** (sprite sheets, parallax layers, particle system),
  not copied from Dustin Simulator's engine.
- **Structure inside the file:** readable sections (`<script type="module">` is
  not available file://-friendly cross-browser for data: imports — so a single
  classic `<script>` with clear module-like sections is fine). Keep the file
  organized enough that a human can find the sprite tables, the audio sequencer,
  the level data, and the brand gag without a search party.

**Milestone 2 decisions (2026-12-14, engine skeleton):**

- **Screen:** 320×224 back buffer (the Mega Drive's H40 mode, 40×28 tiles of
  8×8), integer-scaled to the window. Colors are 9-bit (3 bits per channel) in
  four named palettes of 15 colors.
- **Loop:** fixed 60 Hz simulation steps decoupled from display refresh, at most
  5 catch-up steps per frame. Input is sampled once per step; a tap shorter than
  one step still registers.
- **Controls:** arrows/WASD move · Z/J fire · X/K/Space jump · C/L knife ·
  Enter start · Esc back · M mute. Standard-mapping gamepads work too.
- **Audio engine:** one sequencer scheduling against the Web Audio clock. FM
  channels are two-operator FM voices standing in for the YM2612's four
  operators; PSG channels are square waves with 4-bit volume; noise is a 16-bit
  LFSR; FM6 plays one synthesized 8-bit, 11 kHz drum sample at a time. Starting a
  cut replaces the one playing, as era sound drivers did.
- **Embedded music:** `music/tools/embed_notes.py` (run by `music/build.sh`)
  copies the note JSON into `index.html` between the `NPCF-NOTES` markers. This
  is a developer convenience, not a build step: the committed `index.html` runs
  as-is.
- **Scene flow:** power-on card (browsers need a key press before audio) →
  brand splash → title → game. The brand rolls at page load and again on every
  press of START at the title. A `?brand=` pin survives re-rolls; its accent,
  "presents" phrase and rat word are derived from an FNV-1a hash of the name.
- The game scene is an engine test card until milestone 3 replaces it.

## 3. Gameplay

- **Genre (hybrid, per Devin 2026-12-14):** **side-scrolling run-and-gun stages**
  as the campaign spine — 8-way aiming, jump, crouch, melee — interleaved with
  **top-down "sweep" sections** in the Rambo III (Mega Drive) idiom: 8-way
  movement with free backtracking through right-angled compounds, and the
  signature **standing auto-sweep** (fire while moving = straight shot; fire
  while standing = left-to-right machine-gun wave). Boss duels in the sweep
  sections flip perspective **behind the hero** for charged-bow duels — the
  natural home of the Sleigh-Copter and the two-phase chained Bumble.
- **Rambo III mechanics to honor** (per the source sweep, reference repo
  `research/rambo3-1989-sweep.md`): one-hit kills with lives + respawn
  invulnerability in the top-down sections; **knife kills feed the economy**
  (best drops + escalating score — safe gun play starves the player); objective
  gates (rescue the elves / destroy the stockpiles) with an alarm-and-escape
  enemy flood beat; all weapons carried from the start, no weapon-progression
  ladder; slow, dodgeable enemy bullets.
- 2-player local co-op where the engine can support it (alternating turns is
  era-legitimate if simultaneous is too heavy).
- **Player:** Rudolph — red bandana, torn olive tactical vest, sleigh-bell
  bandolier, glowing nose. Run, jump, shoot, knife melee.
- **Primary weapons:** candy-cane bow (explosive-tipped arrows), combat knife,
  snowball bazooka (limited-ammo pickup). Bell bandolier = ammo/armor pickup.
- **Nose Flash (special):** chargeable screen-wide stun, doubles as a light
  source in dark sections. Meter justified by the toy line's
  "BATTERIES NOT INCLUDED" joke — the heads-up display (HUD) meter is literally
  a battery.
- **Support cast (NPCs / cutscene / optional co-op):** Yukon Cornelius
  (pickaxe, revolver, dynamite — demolition expert), Hermey the Elf (combat
  medic, dental pliers, repairs), Commando Santa (M16, radio — calls a sleigh
  airstrike), Sam the Snowman (candy-cane minigun).
- **Enemies:** rogue elves, wind-up attack toys, toy soldiers, turrets, and the
  recurring giant boss **Bumble the Abominable Snowmonster** — "Deluxe 9-inch
  enemy combatant", two-phase fight: chained (club/flail, slow heavy melee) →
  enraged at ~50% health points (HP) (battle-damaged head, speed up, roar
  shockwave that stuns).
- **Stages:** 1) Snowbound Perimeter (pine forest, watchtowers, landmines under
  snow) → 2) Burning Toy Factory (conveyors, molten vats, breakable catwalks)
  → 3) Fort North Pole (palisades, searchlights that spawn waves, missile
  turret) → 4) Blizzard Ridge & Bumble's Lair (low visibility — the nose lights
  the way). **Boss flight:** the Sleigh-Copter (Santa's sleigh as gunship) over
  the final approach.
- **Pickups:** Hot Cocoa (health), Golden Bells (ammo/score), Peppermint
  Rockets (weapon upgrade), Batteries (refill Nose Flash meter).
- **Lives/continue:** arcade rules. Death screen: "NOW HE'S NOT PLAYING."
  Continue screen: toy-ad style "CAN RUDOLPH SAVE CHRISTMAS? YOU DECIDE!"

## 4. Presentation

- **Art:** 16-bit pixel art with Rankin/Bass felt/puppet texture — soft rounded
  silhouettes, glossy button eyes, fuzzy felt fur edges — contrasted with
  fiery explosions and military hardware. Icy blues/whites/greens vs. explosion
  oranges/reds.
- **Feel:** stop-motion flavor — slightly stepped (low-frame) idle/walk
  animation cycles evoke 12-frames-per-second puppet animation; screen shake
  and heavy spark/ember particles on explosions.
- **UI/HUD:** toy-blister-card visual language. Health = candy canes; ammo =
  bell icons; special meter = battery. Comic sound-effects (sfx) callouts
  ("BLAM!", "CRASH!", "KABOOM!") as sprite pops. Chiseled gold 3-D metallic
  title logo.
- **Attract mode:** recreate the 1984 commercial storyboard (see reference repo,
  `analysis/vision-analysis.md` §IMG_7627) — kids on a living-room rug, Bumble
  bursting the fort gates, a hand pressing Rudolph's nose button, the squad
  charging, product beauty shot.

## 5. The name gags (REQUIRED — both roll per game entry)

**Two randomized near-miss gags, both from Devin directives:**

1. **The developer name ("Bonchmade" family)** — the publisher/developer credit
   changes spelling **every time the player enters the game**, and every surface
   that mentions the studio (splash screen, title screen, credits, HUD bug,
   "©(brand)" lines) uses whatever spelling was rolled for that session.
2. **The in-world producer ("Rankin/Bass" family)** — the toy line's studio
   ("RANKIN/BASS TOYS" on cards, © lines, posters, the announcer tag) is a
   randomized near-miss of "Rankin/Bass" from the same generator philosophy,
   rolled with the developer name, and **never the exact real string** in-world.

Reproduce the same variation family, not a new one. From the original
`brand.js`:

```text
ONSET  = ['B', 'B', 'B', 'B', 'Bl', 'Bl', 'Br', 'Bw']
V1     = ['o', 'o', 'o', 'e', 'e', 'a', 'u', 'i', 'oo', 'ou']
CODA   = ['nch', 'nch', 'nch', 'nch', 'nk', 'nk', 'nsh', 'mch', 'ntch', 'lch']
second = 'm' + pick(TAIL)
TAIL   = ['aid','aid','ade','ate','ate','ayd','ant','aint','onk','onk','unk',
         'ode','ood','ead','eed','ald','oid','ake','ait','ond','aide','ump']
NEVER  = ['benchmade']   # the one spelling it must never land on
```

Name = `ONSET + V1 + CODA + second`, weighted lists verbatim. Mostly one word;
sometimes two words; sometimes it forgets its capital (~20% / ~36% split as in
the original). Support a `?brand=Whatever` Uniform Resource Locator (URL) pin
(sanitized, max 24 chars, and asking for the real knife company's name silently
gets today's roll instead). A rat says the first word up to its "m": "bonch." —
keep a `first`-word derivative for in-world text if the game has one. Accent
colors and "presents" variants ("regrets to present", "presents (quality since
Tuesday)", etc.) come along too. See `docs/brand-gag.md` for the full contract.

## 6. Theme music

**Inspiration: *Kung Fury* (2015)** — upbeat 1980s synth-rock: driving beat,
sleigh bells as the percussive gimmick, heavy electric guitar riff, kids
chanting the title, explosive sfx, fast-talking toy-announcer tag. The full
jingle lyrics (from the origin thread, 2026-12-14) are in the reference repo
and are the composition brief — verse, chanted hook ("NORTH POLE! COMMANDO
FORCE!"), verse, announcer tag, bright outro tag.

**Pipeline (LilyPond is the composition source of truth):**

1. Compose in LilyPond (`.ly`): full arrangement — intro, main loop, stinger
   cuts — as the single source of truth.
2. Compile to **engraved score Portable Document Format (PDF) + Musical
   Instrument Digital Interface (MIDI)** from the same source.
3. **"Real" version:** full-band render from the MIDI (synthesized
   instruments, actual-instrument recording later). Toolchain decision
   (fluidsynth/soundfonts vs. Apple Downloadable Sounds (DLS) vs. others on
   macOS arm64) is being researched — see the LilyPond-workflow research
   stream; pick the recommended toolchain, don't improvise two.
4. **16-bit version:** era-appropriate chiptune arrangement of the same score
   (frequency-modulation (FM)/programmable sound generator (PSG) synthesis à la
   Sega Genesis YM2612-era, tight loop lengths) — this is the one that actually
   ships **in the game**.

5. **In-game:** the 16-bit arrangement is sequenced in Web Audio (no audio
   files — note/frequency/duration tables or equivalent compact encoding).
   MIDI is retained in the repo for the future live-instrument cut.

**Legal red line (per the parody-law brief, reference repo):** zero melodic or
lyric quotation of the 1949 "Rudolph the Red-Nosed Reindeer" song, and no
recognizable melodic phrase from any specific protected track. Genre and style
are free; the melody and lyrics must be entirely original.

**Milestone 1 decisions (2026-12-14, refines the pipeline above):**

- **Theme:** original melody, E minor at ♩=144, lifting to E major on the final
  tag. Full jingle = Intro 4 · Verse 8 · Chant 4 · Verse 8 · Chant 2 · Break 2 ·
  Announcer 4 · Tag 4 bars (~60 s). No quoted melodies from the 1949 song, the
  1964 special, *Kung Fury*, or RAMBO III.
- **Source layout:** one `music/partials/<instrument>.ily` per part, one variable
  per section; `npcf-theme.ly` (vocal jingle, PDF + articulated MIDI) and
  `npcf-cuts.ly` (in-game cuts) assemble them through score-template music
  functions. Plain concatenation of section variables replaces `\tag` selection —
  the cuts are re-orderings, not alternates.
- **In-game cuts:** `intro` (4 bars, title screen, then hands off to `loop`),
  `loop` (16 bars: verse · chant · riff/hook), stingers `start`, `clear` (2 bars
  each) and `gameover` (2 bars, ♩=100).
- **Chip channel map (YM2612 + SN76489 budget):** Lead → FM1, Guitar dyad →
  FM2 (low) + FM4 (high), Bass → FM3, kick/snare/toms → FM6 in DAC (8-bit PCM)
  mode, Arp → PSG1 square, hats/sleigh bells/crash → PSG noise. **FM5, PSG2 and
  PSG3 stay free for sound effects**, as era sound drivers did.
- **Note data:** `music/build/npcf-notes.json`, format `npcf-notes/1`: per cut,
  per channel, events `[tick, duration, note, volume]` at 24 ticks per beat,
  MIDI note numbers (drum names on FM6/noise), 4-bit volume. Every channel is
  monophonic. Generated by `music/tools/midi2notes.py` (Python stdlib) instead of
  the brief's `@tonejs/midi`, so the toolchain has no npm dependency.
- **Real-band render:** FluidSynth with `MuseScore_General.sf3` (MIT), which the
  brief lists as a drop-in alternative to GeneralUser GS and is already installed.
  Shareable copy is `build/npcf-theme-band.m4a`; the WAV master stays local.
- Build everything with `music/build.sh`.

Music assets and `.ly` sources live in this repo under `music/`; workflow docs
that don't touch copyrighted material may also go here, copyrighted research
material goes to the private reference repo.

## 7. Repo layout (target)

```
index.html          # the entire game
SPEC.md             # this file
README.md
docs/brand-gag.md   # the Bonchmade variation contract
music/              # LilyPond source of truth + build.sh
  partials/         #   one .ily per instrument part
  tools/            #   midi2notes.py (MIDI -> game note JSON)
  build/            #   generated: PDFs, MIDI, npcf-notes.json, band render
assets-src/         # sprite/art sources used to build embedded assets (if any)
```

## 8. Non-goals

- No engine work in the scaffold — Claude Code generates it (Devin kicks it
  off from this repo).
- No Dustin Simulator asset reuse — concept-level inspiration only (single
  HTML, brand gag), not code or art.
- No online features, no accounts, no network calls at runtime.
- No spell-checker for the developer's name. That's the point.

## Acronyms

| Acronym | Full phrase |
|---|---|
| DLS | Downloadable Sounds (Apple/CoreMIDI soundfont format) |
| FM | Frequency Modulation (synthesis) |
| HP | Health Points |
| HUD | Heads-Up Display |
| MIDI | Musical Instrument Digital Interface |
| NES | Nintendo Entertainment System |
| NPC | Non-Player Character |
| PDF | Portable Document Format |
| PSG | Programmable Sound Generator |
| SNES | Super Nintendo Entertainment System |
| sfx | Sound Effects |
| UI | User Interface |
| URL | Uniform Resource Locator |
| YM2612 | Yamaha OPN2 six-channel FM sound chip (Sega Genesis) |
