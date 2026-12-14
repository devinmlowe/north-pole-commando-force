\version "2.26.0"
%% NORTH POLE! COMMANDO FORCE — Main Theme (full vocal jingle, "real band")
%% Source of truth for the engraved score and the expressive MIDI that
%% FluidSynth renders. Build with music/build.sh.

\include "articulate.ly"
\include "partials/harmony.ily"
\include "partials/vox.ily"
\include "partials/lyrics.ily"
\include "partials/lead.ily"
\include "partials/guitar.ily"
\include "partials/bass.ily"
\include "partials/arp.ily"
\include "partials/drums.ily"
\include "partials/band.ily"

\header {
  title = "NORTH POLE! COMMANDO FORCE"
  subtitle = "Main Theme — TV-spot jingle (1984 toy line)"
  composer = "Music: original composition for NPCF"
  poet = "Words: from the origin thread, 2026-12-14"
  tagline = "Engraved with LilyPond. Clean-room original; no quoted melodies."
}

#(set-global-staff-size 16)
\paper { #(set-paper-size "letter") }

structFull = {
  \tempo "Driving synth-rock" 4 = 144
  \sectionLabel "Intro"     s1*4
  \sectionLabel "Verse 1"   s1*8
  \sectionLabel "Chant"     s1*4
  \sectionLabel "Verse 2"   s1*8
  \sectionLabel "Chant"     s1*2
  \sectionLabel "Break"     s1*2
  \sectionLabel "Announcer" s1*4
  \sectionLabel "Tag"       s1*4
  \fine
}

themeChords = { \chIntro \chVerse \chChant \chVerse \chChantShout \chBreak \chAnnouncer \chTag }

theme = \jingle \structFull
  { \voxIntro \voxVerseOne \voxChant \voxVerseTwo \voxChantShout \voxBreak \voxAnnouncer \voxTag }
  { \lyrVerseOne \lyrChant \lyrVerseTwo \lyrChantTwo \lyrTag }
  { \leadHook \leadVerseOne \leadChant \leadVerseTwo \leadChantTwo \leadBreak \leadAnnouncer \leadTag }
  { \gIntro \gVerse \gChant \gVerse \gChantShout \gBreak \gAnnouncer \gTag }
  { \bIntro \bVerse \bChant \bVerse \bChantShout \bBreak \bAnnouncer \bTag }
  { \aIntro \aVerse \aChant \aVerse \aChantShout \aBreak \aAnnouncer \aTag }
  { \drIntroUp \drVerseUp \drChantUp \drVerseTwoUp \drShoutUp \drBreakUp \drAnnouncerUp \drTagUp }
  { \drIntroDown \drVerseDown \drChantDown \drVerseTwoDown \drShoutDown \drBreakDown \drAnnouncerDown \drTagDown }

\score {
  \withChords \themeChords \theme
  \layout { \context { \Staff \RemoveAllEmptyStaves } }
}

%% MIDI-only score: articulate shapes the performance without touching print.
\score {
  \articulate \theme
  \midi { }
}

%% Vocal line alone, exact written durations plus lyric events: the input for
%% singing synthesizers (see tools/vox_export.py).
\book {
  \bookOutputName "npcf-vox"
  \score {
    <<
      \new Staff \with { midiInstrument = "choir aahs" } {
        \keyTime << { \tempo 4 = 144 } \new Voice = "voxOnly" {
          \voxIntro \voxVerseOne \voxChant \voxVerseTwo \voxChantShout \voxBreak \voxAnnouncer \voxTag
        } >>
      }
      \new Lyrics \lyricsto "voxOnly" { \lyrVerseOne \lyrChant \lyrVerseTwo \lyrChantTwo \lyrTag }
    >>
    \midi { }
  }
}
