%% Vocal line (Saturday-morning-cartoon singers + kids' chant).
%% Melody is original. Lyrics: origin thread, 2026-12-14 (reference repo).
%% Absolute octave anchored at middle C: e = E4, e' = E5.

voxIntro = { R1*4 }

voxVerseOne = \fixed c' {
  r8 e\f e e g4 a8 g | a8 b4 a8 g4 r4 |
  r8 g16 g a8 b b a g4 | fis8 g a b c'4 b4 |
  r8 c' c' c' c' b a4 | a8 b c' d' e'2 |
  r8 d' d' d'4 b8 b g | a8 b e2 r4 |
}

voxVerseTwo = \fixed c' {
  r8 e16\f e e8 e g g a4 | a8 a b a g4 r4 |
  r8 g16 g a8 b b a g4 | fis8 g a4 b2 |
  r8 c' c' c' c' b a4 | a8 b c' d' e'2 |
  r8 d' d' d' d'4 b8 g | a8 b e2 r4^\markup \bold "(ZAP! BOOM!)" |
}

%% Kids shouting: cross noteheads mark the chant as shouted, pitches are the
%% approximate shout contour (and what the chip lead plays).
voxChantShout = \fixed c' {
  \override NoteHead.style = #'cross
  e'4\ff^\markup \italic "kids, shouted" e' r8 d' d' e' | g'4 r4 r2 |
  \revert NoteHead.style
}

voxChantSing = \fixed c' {
  r8 g\f g a b4 b8 c' | d'8 e'2.. |
}

voxChant = { \voxChantShout \voxChantSing }

voxBreak = { R1*2 }

voxAnnouncer = {
  r1^\markup \override #'(line-width . 72) \small \italic \wordwrap-string
    #"Fast-talking toy announcer over the fading riff: “Rudolph, Yukon, Hermey, Commando Santa, and the Deluxe 9-inch Abominable Snowmonster — each sold separately. Batteries not included. From Rankle/Bass Toys!”"
  r1 r1 r1
}

voxTagSing = \fixed c' {
  g8\ff g a b a b4. | r8 c' c' c' d' d'4 d'8 | fis'8 gis'2.. |
}

voxTag = { \voxTagSing r1 }
