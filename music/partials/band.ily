%% Score templates. One staff per chip channel group, General MIDI
%% instruments for the "real band" render.

keyTime = { \key e \minor \time 4/4 }

drumStaff = #(define-music-function (up down) (ly:music? ly:music?)
  #{
    \new DrumStaff \with {
      instrumentName = "Drums" shortInstrumentName = "Dr."
    } << \new DrumVoice { \voiceOne #up } \new DrumVoice { \voiceTwo #down } >>
  #})

bandStaves = #(define-music-function (lead gtr bass arp up down)
               (ly:music? ly:music? ly:music? ly:music? ly:music? ly:music?)
  #{
    <<
      \new Staff \with {
        instrumentName = "Lead" shortInstrumentName = "Ld."
        midiInstrument = "lead 2 (sawtooth)"
      } { \keyTime #lead }
      \new Staff \with {
        instrumentName = "Guitar" shortInstrumentName = "Gtr."
        midiInstrument = "distorted guitar"
      } { \clef "treble_8" \keyTime #gtr }
      \new Staff \with {
        instrumentName = "Bass" shortInstrumentName = "Bs."
        midiInstrument = "electric bass (pick)"
      } { \clef "bass_8" \keyTime #bass }
      \new Staff \with {
        instrumentName = "Arp" shortInstrumentName = "Arp"
        midiInstrument = "lead 1 (square)"
        midiBalance = #0.0
      } { \keyTime #arp }
      \drumStaff #up #down
    >>
  #})

%% Full vocal jingle: structure + vox/lyrics + band.
jingle = #(define-music-function (struct vox lyr lead gtr bass arp up down)
           (ly:music? ly:music? ly:music? ly:music? ly:music? ly:music? ly:music? ly:music? ly:music?)
  #{
    <<
      \new Staff \with {
        instrumentName = "Vox" shortInstrumentName = "Vx."
        midiInstrument = "choir aahs"
      } { \keyTime << #struct \new Voice = "vox" { #vox } >> }
      \new Lyrics \lyricsto "vox" { #lyr }
      \bandStaves #lead #gtr #bass #arp #up #down
    >>
  #})

%% Instrumental game cut: structure rides on the Lead staff.
cut = #(define-music-function (struct lead gtr bass arp up down)
        (ly:music? ly:music? ly:music? ly:music? ly:music? ly:music? ly:music?)
  #{ \bandStaves { << #struct #lead >> } #gtr #bass #arp #up #down #})

%% Chords on top for the engraved edition only.
withChords = #(define-music-function (chords music) (ly:music? ly:music?)
  #{ << \new ChordNames { #chords } #music >> #})
