# The developer-name gag — "Bonchmade" variations

**Rule:** the studio/publisher name is spelled differently **every time the
player enters the game**, and every surface that mentions the studio — splash
screen, title screen, credits, © line, heads-up display (HUD) bug, posters —
uses that session's
spelling. This is the same gag as Dustin Simulator, same variation family,
ported per user direction ("same variations of Bonchmade as before").

It began as a knock-off of a good knife company's name, on a bad wooden knife,
and it has never been spelled the same way twice since:
*Bonchmate, Blenchmant, Bonk Monk.*

## Generation algorithm (port from Dustin Simulator `brand.js`)

```js
const ONSET   = ['B', 'B', 'B', 'B', 'Bl', 'Bl', 'Br', 'Bw'];
const V1      = ['o', 'o', 'o', 'e', 'e', 'a', 'u', 'i', 'oo', 'ou'];
const CODA    = ['nch', 'nch', 'nch', 'nch', 'nk', 'nk', 'nsh', 'mch', 'ntch', 'lch'];
const TAIL    = ['aid', 'aid', 'ade', 'ate', 'ate', 'ayd', 'ant', 'aint', 'onk', 'onk',
                 'unk', 'ode', 'ood', 'ead', 'eed', 'ald', 'oid', 'ake', 'ait', 'ond',
                 'aide', 'ump'];
const ACCENTS = ['#e0607a', '#e0607a', '#3fb7c8', '#e8a020', '#7fc050'];
const PRESENTS = ['presents', 'presents', 'presents', 'regrets to present',
                  'presents, apparently', 'is proud to have been involved in',
                  'presents (quality since Tuesday)'];
const NEVER   = ['benchmade']; // the one spelling it must never land on
```

1. `first  = pick(ONSET) + pick(V1) + pick(CODA)` — e.g. "Bonch", "Blenk", "Bransh".
2. `second = 'm' + pick(TAIL)` — e.g. "mate", "monk", "made".
3. Retry while `(first + second).toLowerCase()` is in `NEVER`.
4. Casing roll `r = rnd()`:
   - `r < 0.20` → two words: `"Bonch Made"` (second word capitalized)
   - `r < 0.36` → all lowercase: `"bonchmade"`
   - else → one word: `"Bonchmade"`
5. Session output:
   - `name` — the spelling of the day
   - `first` — `first.toLowerCase()`, what a rat says: `"bonch."`
   - `accent` — one of `ACCENTS`
   - `presents` — one of `PRESENTS`

## Pinning

`?brand=Whatever` in the URL pins the spelling (original behavior, kept):

- Sanitize: strip everything outside `[A-Za-z '-]`, cap at 24 chars.
- Asking for the real knife company's name ("benchmade") silently gets today's
  random spelling instead.
- Derivatives (`first`, accent, "presents") are hashed from the pinned name so
  everything stays consistent.

## When it re-rolls

Dustin Simulator rolled once per page load. **NORTH POLE! COMMANDO FORCE rolls
once per game entry** (each time the player starts/enters the game from the
attract/title screen), per the user's direction — so a continue or respawn does
not re-roll, but returning to the title and pressing start does.

## Surfaces that must use the session spelling

- Splash: `<BRAND> presents…` (use the rolled `presents` phrase)
- Title screen footer: `© <year> <BRAND> — MADE IN THE NORTH POLE`
- Credits/"the studio" in any cutscene text
- HUD bug / build string if present
- Any in-world poster, marquee, or "publisher" mention

---

# The studio-name gag — "Rankin/Bass" near-miss (REQUIRED, Devin directive 2026-12-14)

**Rule (Devin, 2026-12-14):** the randomized near-miss method applies to the
"Rankin/Bass" name **wherever it might exist in-world**. The in-world producer
behind the toy line — the thing that stamps "RANKIN/BASS TOYS" on the blister
cards, © lines, credits, posters, and the announcer tag — is a **randomized
near-miss of "Rankin/Bass"**, re-rolled with the developer name at every game
entry, and it must **never render the exact real string** "Rankin/Bass" as the
in-world studio.

Same philosophy, different word-shape:

```js
const RANK_FIRST  = ['Rankin', 'Rankin', 'Rankin', 'Rankle', 'Ranken', 'Rancin', 'Raskin', 'Ramkin', 'Wrankin'];
const RANK_SECOND = ['Bass', 'Bass', 'Bass', 'Bazz', 'Blass', 'Buss', 'Bost', 'Basse'];
const RANK_NEVER  = ['rankin/bass']; // the one pair it must never land on

studioName = pick(RANK_FIRST) + '/' + pick(RANK_SECOND); // e.g. "Rankle/Bass", "Rankin/Bazz", "Rancin/Blass"
```

Mostly it keeps "Rankin" and misses "Bass" (or vice versa) so the joke reads
instantly on a toy card; occasionally it misses both.

## Where the rolled studio name is used

- Toy-card branding: "From `<STUDIO>` Toys!"
- In-world © lines: "©1984 `<STUDIO>` PRODUCTIONS — MADE IN THE NORTH POLE"
- Credits and any in-world poster/marquee/billing block
- The "Rankin/Bass-style" **descriptive** references in this repo's real-world
  prose (SPEC, README) are fine as-is — they describe the real tradition and
  are not the in-world brand.

## Pre-rendered media: one frozen roll

Re-rolling is a runtime trick, so pre-rendered artifacts can't participate —
each pre-rendered take freezes one roll, era-style, as if it were *the*
recording from 1984. The theme music announcer line (music vox) is recorded as
**"From Rankle/Bass Toys!"** — that spelling is permanent for the recording.
If the vox is ever re-recorded, keep "Rankle/Bass" unless Devin says otherwise;
any *new* pre-rendered artifact rolls once at creation time and freezes.
