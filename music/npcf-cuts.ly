\version "2.26.0"
%% NORTH POLE! COMMANDO FORCE — in-game cuts (16-bit arrangement source).
%% Same material as npcf-theme.ly, re-cut for the game: title intro, gameplay
%% loop, and state-change stingers. Each staff maps to one chip channel:
%%   Lead -> FM1   Guitar -> FM2 (low) + FM4 (high)   Bass -> FM3
%%   Arp -> PSG1   Drums down -> FM6/DAC   Drums up -> PSG noise
%%   FM5, PSG2, PSG3 stay free for sound effects (as era drivers did).
%% Plain (non-articulated) MIDI per cut feeds tools/midi2notes.py.

\include "partials/harmony.ily"
\include "partials/vox.ily"
\include "partials/lead.ily"
\include "partials/guitar.ily"
\include "partials/bass.ily"
\include "partials/arp.ily"
\include "partials/drums.ily"
\include "partials/band.ily"

\header {
  title = "NORTH POLE! COMMANDO FORCE"
  subtitle = "In-game cuts — 16-bit arrangement (YM2612 + SN76489 budget)"
  composer = "Original composition for NPCF"
  tagline = ##f
}

#(set-global-staff-size 16)
\paper { #(set-paper-size "letter") }

tempoMain = \tempo 4 = 144

cutIntro = \cut { \tempoMain \sectionLabel "Title intro (→ loop)" s1*4 }
  \leadHook \gIntro \bIntro \aIntro \drIntroUp \drIntroDown

cutLoop = \cut {
    \tempoMain
    \sectionLabel "Gameplay loop: verse" s1*8
    \sectionLabel "chant" s1*4
    \sectionLabel "riff + hook (loops to verse)" s1*4
  }
  { \voxVerseOne \leadChantInst \leadHook }
  { \gVerse \gChant \gIntro }
  { \bVerse \bChant \bIntro }
  { \aVerse \aChant \aIntro }
  { \drVerseUp \drChantUp \drIntroUp }
  { \drVerseDown \drChantDown \drIntroDown }

cutStart = \cut { \tempoMain \sectionLabel "Mission start" s1*2 }
  \leadStart \gStart \bStart \aStart \drStartUp \drStartDown

cutClear = \cut { \tempoMain \sectionLabel "Stage clear" s1*2 }
  \leadClear \gClear \bClear \aClear \drClearUp \drClearDown

cutGameover = \cut { \tempo "Lament" 4 = 100 \sectionLabel "Game over — NOW HE'S NOT PLAYING" s1*2 }
  \leadGameover \gGameover \bGameover \aGameover \drGameoverUp \drGameoverDown

%% Engraved edition of all cuts.
\book {
  \bookOutputName "npcf-cuts"
  \score { \withChords \chIntro \cutIntro
           \header { piece = "1. Title intro" } \layout { } }
  \score { \withChords { \chVerse \chChant \chIntro } \cutLoop
           \header { piece = "2. Gameplay loop (16 bars)" } \layout { } }
  \score { \withChords \chStart \cutStart
           \header { piece = "3. Stinger — mission start" } \layout { } }
  \score { \withChords \chClear \cutClear
           \header { piece = "4. Stinger — stage clear" } \layout { } }
  \score { \withChords \chGameover \cutGameover
           \header { piece = "5. Stinger — game over" } \layout { } }
}

%% One MIDI per cut (MIDI-only books produce no PDF).
\book { \bookOutputName "npcf-cut-intro"    \score { \cutIntro    \midi { } } }
\book { \bookOutputName "npcf-cut-loop"     \score { \cutLoop     \midi { } } }
\book { \bookOutputName "npcf-cut-start"    \score { \cutStart    \midi { } } }
\book { \bookOutputName "npcf-cut-clear"    \score { \cutClear    \midi { } } }
\book { \bookOutputName "npcf-cut-gameover" \score { \cutGameover \midi { } } }
