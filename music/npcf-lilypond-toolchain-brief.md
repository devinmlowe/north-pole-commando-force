# NPCF theme-music pipeline research brief
## Advanced LilyPond usage + MIDI-to-audio/chiptune toolchain (macOS arm64)

**Date:** 2026-12-14 · **Author:** lead-researcher (Nova fleet) · **For:** NORTH POLE! COMMANDO FORCE music stream
**Scope:** research and toolchain selection only — no composition, no game-engine work.
**Citations:** inline `[n]` map to the Sources list at the bottom. `[unverified]` marks a claim from agent knowledge that was not independently sourced.

---

## 0. BLUF

LilyPond covers everything the source-of-truth needs: one `.ly` file set yields the engraved PDF score *and* per-instrument MIDI, with expressive performance baked in by the stock `articulate.ly` script (dynamics, articulations, trills, tempo ramps → real MIDI events) plus `midiChannelMapping`, per-staff pan/balance/expression properties and the `Staff_performer`-to-Voice trick for per-voice instrumentation. For the "real band" render there is exactly one sane headless path on macOS arm64: **FluidSynth + SoundFont 2 (`SF2`) bank**, because Apple ships no working command-line MIDI player (`afplay` cannot play MIDI at all). For the 16-bit cut, no tracker cleanly imports MIDI except **FamiStudio** (NES/8-bit) — Furnace explicitly refuses MIDI import — so the practical split is: FamiStudio for a semi-automatic 8-bit pass, and for the in-game single-HTML soundtrack, **skip audio files entirely** and drive a small Web Audio PSG synthesis engine from note-event JSON generated from the same LilyPond MIDI (`@tonejs/midi` parses the `.mid` at build time). Era-correctness guardrail: the 1989 Sega *Rambo III* is the Mega Drive release running on Yamaha YM2612 six-channel frequency-modulation synthesis plus TI SN76489 programmable sound generator — six FM voices + three square/noise PSG voices + 8-bit pulse-code modulation drum samples is the ceiling the chiptune arrangement should feel like.

### Recommended toolchain in ten lines

1. Compose in LilyPond; `music/partials/*.ily` includes define one variable per instrument part.
2. `music/npcf-theme.ly` assembles tagged layers (`\tag #'intro`, `#'loop`, `#'stinger`, `#'jingle`) — sections selected per output.
3. Build: `lilypond npcft-theme.ly` → engraved PDF + expressive MIDI (`articulate` applied in a MIDI-only `\score`).
4. Real-band render: `brew install fluidsynth` + GeneralUser GS SoundFont; `fluidsynth -ni -F npcf-real.wav -r 48000 <sf2> npcft.mid`.
5. Convert WAV to AAC (`AAC`) stereo via `afconvert` for the album cut; keep the WAV master offline.
6. Chiptune data: Node script using `@tonejs/midi` converts `npcft.mid` → compact note-event JSON keyed by track.
7. Game plays a tiny hand-written Web Audio PSG engine (square/pulse lead+bass, noise drums, DAC-style sample jingle tag) from that JSON — no megabyte libraries, loops natively.
8. Optional 16-bit-mastering pass when wanted: import the MIDI into **FamiStudio** (desktop), fix polyphony collisions, export WAV.
9. Genesis-flavored FM variant: re-track in **Furnace** (YM2612 + SN76489), export WAV/VGM; manual entry, MIDI input only.
10. MIDI retained verbatim in `music/` for the future live-instrument recording session.

---

## 1. Expressive MIDI from LilyPond

LilyPond emits Standard MIDI Files from any `\score { … \midi { } }` block alongside (or instead of) engraved output; the two outputs live in separate `\score` or `\bookpart` blocks so the print edition never has to change.[1]

**What survives into MIDI by default** (v2.24 Notation Reference, "Supported notation for MIDI"): pitches, durations/tuplets, ties, chord names, breath marks, lyrics, rehearsal marks, `\tempo` changes, tremolos (non-`:n` form), simple articulations — staccato, staccatissimo, accent, marcato, portato — crescendi/decrescendi rendered as a linear volume ramp between extremes, and the full dynamic range `ppppp`…`fffff` including `mp`, `mf`, `sf`.[22] Microtones carry through pitch bend where the player supports it.[22]

**The `articulate` script is the expressiveness lever.** `\include "articulate.ly"` + wrapping the music in `\articulate` makes MIDI honor ornaments (mordents, trills, turns), slurs/phrasing slurs, tenuto, appoggiaturas (auto-halved), and rallentando/accelerando/ritardando/a tempo, by "time-scaling" notes to match articulation and tempo indications.[3][22] Its source doubles as a tuning surface: the variables defined in `ly/articulate.ly` control its note-shortening behavior and can be overridden per project.[4]

Two documented pitfalls matter for a game score:[3]
- `\articulate` **also changes the engraved output** (shortened notes become literally what prints) and it shortens plain un-articulated notes and chords — bad news for sustained pads/organ-type sounds.
- Same for the `swing` script (`\tripletFeel`, `\applySwing`) — irregular spacing leaks into print unless swing lives only in the MIDI-dedicated `\score`.

**Consequence for NPCF:** engrave from a clean `\layout {}` score; put `\articulate << … >>` inside a second, MIDI-only `\score`. This is the canonical workaround the docs themselves suggest for `swing`.[3]

**Instrument assignment, balancing and overrides**

- Per-staff/per-voice instrument: `\set Staff.midiInstrument = #"electric guitar (clean)"` (General MIDI names). Two voices on one staff can get different instruments and channels by moving `Staff_performer` from `Staff` to `Voice` context inside the `\midi` block — documented snippet included below in §4.[11]
- Channel allocation: `Score.midiChannelMapping = #'staff | 'instrument | 'voice`. `'instrument` groups all staves sharing one GM instrument onto one channel — useful once staff+lyrics contexts push past the hard 16-channel-per-device MIDI limit, beyond which LilyPond wraps channel numbers around (silently wrong instruments).[11]
- MIDI effects per channel, settable mid-score like any context property: `Staff.midiPanPosition` (-1.0…1.0), `Staff.midiBalance`, `Staff.midiExpression` (useful for hand-made swells over held notes, which LilyPond won't derive automatically), `Staff.midiReverbLevel`, `Staff.midiChorusLevel`. Values convert linearly to 7-bit/14-bit controller data; whether the downstream synth honors them is implementation-dependent — FluidSynth honors pan/expression/reverb/chorus controllers generically as they are standard Control Change messages [unverified].[21]
- Dynamics → loudness: default mapping puts the written dynamic on the channel/voice; `midiExpression` multiplies with it.[21] `articulate` sharpens this further ("takes better control of dynamics").[3][4]

Bottom line: an expressive full-band demo comes out of pure notation — `\p`/`\ff`, hairpins, accents, `\tempo 4 = 152` — no post-processing.

## 2. Real-band rendering on macOS arm64 (SoundFont 2 / CoreMIDI / alternatives)

**Apple gives you almost nothing here.** Verified against current guidance: QuickTime X dropped MIDI playback and "`afplay` does not work" on MIDI files; the remaining native routes are installing legacy QuickTime 7 or writing an `AVMIDIPlayer` wrapper (AVFoundation renders via CoreMIDI/Apple's bundled `DLS` General MIDI bank — "gs_instrument"-era Roland-derived sounds of notably poor quality, swappable only with painful sf2→DLS conversions of questionable licensing cleanliness).[26][14] Verdict: do **not** build the pipeline on Apple's stack; acceptable only as a "hear the notes right now" trick via a small Swift `AVMIDIPlayer` snippet if ever needed.[26]

**Primary toolchain: FluidSynth** — cross-platform SoundFont 2 synthesizer, actively maintained, Homebrew-native on arm64.[26] Core behavior and flags straight from `fluidsynth(1)`:[20]
- `-F, --fast-render=[file]` — "Render MIDI file to raw audio data and store in [file]" — i.e. faster-than-realtime offline bounce.
- `-n` no MIDI input, `-i` no shell: the documented headless incantation `'fluidsynth -ni soundfont.sf2 midifile1.mid …'`.
- `-g` master gain (default 0.2), `-r` sample rate, `-R/-C` reverb/chorus toggles, `-T/-O/-E` audio file type/format/endian, `-K` MIDI channels count.

macOS-specific driver selection for live auditioning is documented upstream: `fluidsynth -a coreaudio -m coremidi font.sf2`.[5]

Exact production commands (all tools brew-installable):

```bash
brew install fluidsynth           # arm64 native
fluidsynth -ni -g 1.0 \
    ~/music/sf/GeneralUserGS.sf2 \
    music/build/npcft.mid \
    -F music/render/npcf-real.wav -r 48000
afconvert -f m4af -d aac -b 256000 music/render/npcf-real.wav music/render/npcf-real.m4a   # ship format for reference listens [unverified flags — check `afconvert -h`]
```

**SoundFont choice:** GeneralUser GS (S. Christian Collins) — a free General MIDI/Roland GS-compatible bank whose stated purpose is literally "composing, playing MIDI files, and retro gaming"; version 2.0.x available via the author's GitHub mirror and pages.[19][26] One bank guarantees deterministic repeatable bounces across machines — which matters because LilyPond writes GM program numbers, and GM compatibility is what maps them sensibly. Alternatives (musescore-general-soundfont is installable via brew as `musescore-general-soundfont` [unverified]) slot into the identical command line.

## 3. Chiptune / 16-bit workflows — and the one that ships in-game

Two distinct deliverables: (a) something era-authentic rendered offline, (b) something that plays inside a single-HTML game forever. They want different tools.

**(a) Tracker path, MIDI-importable — FamiStudio.** Standard MIDI files import directly into desktop FamiStudio: notes, time signature and tempo changes come across; channels map from MIDI track/channel; channel-10 drums can be filtered per key; and — valuable here — there is an explicit **"Import velocity as volume"** option so the `\p`…`\ff` gradient baked in §1 becomes channel-volume automation on the NES side.[6] Hard limits to plan around: the NES APU (Ricoh 2A03) plays **one note per channel** — "any kind of polyphony is not supported," and the importer silently picks newest-vs-current note; expect to thin out chords by hand first.[6] Export side covers WAV, NSF/ROM, FamiTone2 and FamiTracker Text — the latter two being actual game-engine music formats if the project ever grows past single-HTML.[7][6] FamiStudio is NES-gen (8-bit): for the task's "16-bit flavor," treat it as the low-fi bed layer.

**Genesis-grade alternative — Furnace (and DefleMask).** Furnace is a free/open-source multi-system tracker explicitly listing Yamaha FM chips incl. YM2612 (Sega Genesis), Game Boy, C64 SID, PC Engine, NES(+VRC7/FDS) and more, loading/saving DefleMask `.dmf` modules, with audio (.wav) and VGM export, FM macros and wavetable synthesis.[8][9] DefleMask itself exports .vgm/.wav/.rom across Genesis/Game Boy/PCE/NES/C64/Arcade systems.[10] **Neither imports MIDI files**: Furnace's FAQ is blunt — "will Furnace import MIDI files? nope. Furnace is not a MIDI tracker."[15] So the Mega Drive-flavored cut is hand-tracking from the printed LilyPond score (or MIDI-keyboard entry, since Furnace supports live MIDI input devices[8]) — budget real hours for that, or accept the FamiStudio shortcut instead.

**(b) The in-game single-HTML player — recommend JSON + Web Audio, not trackers.**
The browser path starts from the same artifact chain: `@tonejs/midi` reads a `.mid` into plain JavaScript objects (tracks, notes with midi/time/duration/velocity, tempo and CC lists) in any modern bundler or via `<script src="https://unpkg.com/@tonejs/midi">`;[23] the resulting event streams are ideal input for the Web Audio API's oscillator/noise nodes,[25] and Tone.js exists as a batteries-included Web Audio framework if a higher-level scheduler is preferred over hand-rolled timing.[24]

Recommended shape for NPCF specifically:
- Build-time: node script parses `npcft.mid` with `@tonejs/midi`, maps each LilyPond track to a role (lead/bass/chant-pad/drums/jingle-tag), quantizes times, emits one minified `npcft-score.json` (a 30–90 s loop is a few KB).
- Runtime: ~150–250 lines of vanilla Web Audio — square/pulse oscillators for melody+bass (duty cycle per track for timbre variety), white-noise buffer for snare/hat/handclap roles, a looping gain envelope; sleigh-bell jingle done with filtered noise bursts rather than samples; optional single 8-bit sample slot for ZAP!/BOOM! tags echoing the YM2612 DAC trick.[16]
- This keeps the whole soundtrack source-derived (same `.ly` truth), trivially loopable, and costs zero audio payload bytes beyond the JSON — consistent with a single-HTML-file constraint. jsfxr remains the pick for non-music SFX (score hit/explosion zaps) from preset algorithms.[28].

## 4. Advanced LilyPond project structure for a game score

- **One variable per voice/part, minimal structure inside definitions** — the official large-project rule; `\score` layout churns, a `trumpet` definition does not. Tweaks belong in separate style-sheet variables, never interleaved in part files.[12]
- **Includes scale it up:** variable definitions may live in separate files pulled in via `\include` (conventional suffix `.ily`).[13] Suggested tree: `music/partials/*.ily` (parts), `music/styles.ily` (tweaks), `music/npcf-theme.ly` (structure only).
- **Tags are the arrangement mechanism for intro/loop/stinger variants:** "\tag marks a music expression with a name"; `\keepWithTag #'loop` / `\removeWithTag` select which sections compile into each output; docs describe tags as "splicing pieces of music together at different points." That gives game-intro vs. gameplay-loop vs. jingle cuts from one body of music.[13] (Variables handle long combined spans; tags pick among short alternates — both documented in the same section.)[13]
- **Per-voice instruments on one staff** (chant vocals over pad) via moving `Staff_performer` into `Voice` context:

```lilypond
\midi {
  \context { \Staff \remove "Staff_performer" }
  \context { \Voice \consists "Staff_performer" }
}
\tempo 4 = 152
```
with each voice carrying its own `\set midiInstrument = #…`.[11]
- **Scheme escape hatch:** Guile Scheme is reachable inline (`#(…)`, `$(…)`, `#xxx`); LilyPond variables and Scheme values interoperate freely — enough for programmatic section splicing or velocity-table tweaking if tags/variables stop sufficing.[27]. Same section notes the composition rules of thumb used above ("separating the notation from the structure of the score" is itself the doc's advice).[13]
- Score containing repeats compiles them identically into MIDI; for loop-shaped playback in-game the loop point is simply re-aligned to a bar boundary in the JSON build step (§3b) rather than fought inside LilyPond.[unverified approach — implementation decision, not a doc claim]

## 5. What RAMBO 3-era hardware demands musically

Fact base for era-appropriateness of the 16-bit cut:

- The film tie-in games of 1988–89 were multiple titles: Taito's arcade shooter (released March 15, 1989), the Sega **Master System** light-gun game (1988), and the Sega **Mega Drive** overhead run-and-gun released 1989 — the last is the one matching the brief's "RAMBO 3 (Sega, 1989)" reference.[18] The Nova game's run-and-gun framing maps to the Mega Drive lineage, so arrange against Genesis hardware assumptions.
- Sega Genesis/Mega Drive sound generation = **Yamaha YM2612**: six concurrent frequency-modulation synthesis voices, the sixth switchable to 8-bit pulse-code modulation sample playback ("DAC channel", software-timed), feeding a 9-bit DAC; paired in-console with Texas Instruments SN76489 programmable sound generator (three tone generators + one noise channel integrated in later ASICs).[16] Yuzo Koshiro-class practice used exactly this combo.[16]
- Chip-level register realities (timing/clock quirks, freq tables at 7.67 MHz NTSC, etc.) are catalogued on Plutiedev's YM2612 register reference for anyone going deeper than a stylistic nod.[17]

Arrangement implications (interpretation, clearly ours):
- Budget ~6 simultaneous pitched parts max: e.g. lead, counter-lead/harmony, bass, pad-blaster (chords arpeggiated rather than sustained), chant chant-pad doubling lead, drums. Sustained string pads should be faked with fast arpeggio or detuned pair — hallmark of the era.
- Drums via the DAC/sample channel for kick/snare, PSG noise for hats/bells — the sleigh-bell jingle becomes PSG-noise tomtom-tuned bursts, very much in-period.
- Keep at least one PSG voice active always; total texture ≈8 voices tops (6 FM + 3 PSG, realistically shared), loops tight (16–32 bars typical of era BGM [unverified — stylistic norm, not chip limit]).

## 6. Risks & gaps

- **FluidSynth CC honoring** (pan/expression/reverb/chorus from LilyPond MIDI): standard controllers, expected to work; verify with a test render before committing the mix.[21 + own knowledge]
- **NES re-arrangement is lossy by construction** — one-note-per-channel; chord-heavy passages need manual depolyphonization even with FamiStudio's importer settings.[6]
- **Furnace/DefleMask variant = manual transcription effort**; schedule accordingly or descope.[15]
- afconvert flags shown are from operator familiarity; confirm with `afconvert -h` (per-flag drift across macOS versions possible). [unverified]
- Nothing here requires licensing attention: GeneralUser GS is freely distributed with license terms inside the bank;[19] tracker tools are free/open-source (FamiStudio, Furnace, DefleMask free edition tracked separately by its own license terms [10 + unverified commercial-edition terms]).

## Acronyms

| Acronym | Expansion |
|---|---|
| AAC | Advanced Audio Coding |
| APU | Audio Processing Unit (Ricoh 2A03, NES) |
| ASIC | Application-Specific Integrated Circuit |
| BLUF | Bottom Line Up Front |
| CC | Control Change (MIDI controller message) |
| CD | Compact Disc |
| DLS | Downloadable Sounds (sample-instrument format) |
| DAC | Digital-to-Analog Converter |
| EHS | Environmental, Health & Safety |
| FM | Frequency Modulation (synthesis) |
| GM | General MIDI |
| GS | Roland GS (sound-standard superset of GM) |
| JSON | JavaScript Object Notation |
| MIDI | Musical Instrument Digital Interface |
| NES | Nintendo Entertainment System |
| NSF | NES Sound Format |
| NTSC | National Television System Committee (video/color standard) |
| PCM | Pulse-Code Modulation |
| PDF | Portable Document Format |
| PSG | Programmable Sound Generator |
| SNES | Super Nintendo Entertainment System |
| SF2 | SoundFont 2 (sample-bank format) |
| VGM | Video Game Music (interleaved chip-register log format) |
| WAV | Waveform Audio File Format |
| YM2612 | Yamaha OPN2 six-channel FM synthesizer chip |

## Sources

[1] https://lilypond.org/doc/v2.24/Documentation/notation/creating-midi-output — LilyPond Notation: Creating MIDI output
[3] https://lilypond.org/doc/v2.24/Documentation/notation/enhancing-midi-output — LilyPond NR: Enhancing MIDI output (articulate)
[4] https://github.com/lilypond/lilypond/blob/master/ly/articulate.ly — articulate.ly source
[5] https://www.fluidsynth.org/wiki/ExampleCommandLines — FluidSynth command line examples
[6] https://famistudio.org/doc/import — FamiStudio: Importing Songs
[7] https://famistudio.org/doc/export — FamiStudio: Exporting Songs
[8] https://github.com/tildearrow/furnace — Furnace tracker README
[9] https://tildearrow.org/furnace — Furnace site
[10] https://deflemask.com — DefleMask site
[11] https://lilypond.org/doc/v2.24/Documentation/notation/midi-channel-mapping — LilyPond NR: MIDI channel mapping
[12] https://lilypond.org/doc/v2.23/Documentation/usage/large-projects — LilyPond App Usage: Large projects
[13] https://lilypond.org/doc/v2.26/Documentation/notation/different-editions-from-one-source — LilyPond NR: Different editions from one source
[14] https://apple.stackexchange.com/questions/14191/is-it-possible-to-modify-os-x-default-midi-sounds — Ask Different: macOS default MIDI sounds / DLS
[15] https://github.com/tildearrow/furnace/blob/master/doc/1-intro/faq.md — Furnace FAQ
[16] https://en.wikipedia.org/wiki/Yamaha_YM2612 — Yamaha YM2612 (Wikipedia)
[17] https://plutiedev.com/ym2612-registers — Plutiedev YM2612 register reference
[18] https://en.wikipedia.org/wiki/Rambo_III_%28video_game%29 — Rambo III (video game) (Wikipedia)
[19] https://github.com/mrbumpy409/GeneralUser-GS — GeneralUser GS SoundFont (GitHub)
[20] https://man.archlinux.org/man/fluidsynth.1.en — fluidsynth(1) man page
[21] https://lilypond.org/doc/v2.24/Documentation/notation/context-properties-for-midi-effects — LilyPond NR: Context properties for MIDI effects
[22] https://lilypond.org/doc/v2.24/Documentation/notation/supported-notation-for-midi — LilyPond NR: Supported notation for MIDI
[23] https://github.com/Tonejs/Midi — @tonejs/midi (Tone.js MIDI parser)
[24] https://tonejs.github.io — Tone.js
[25] https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API — MDN: Web Audio API
[26] https://apple.stackexchange.com/questions/107297/how-can-i-play-a-midi-file-from-terminal — Ask Different: How can I play a midi file from terminal?
[27] https://extending-lilypond.gitlab.io/en/extending/lily-and-scheme.html — Extending LilyPond: LilyPond and Scheme
[28] https://github.com/chr15m/jsfxr — jsfxr sound effects generator
