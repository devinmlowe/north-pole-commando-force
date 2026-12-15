%% Distorted rhythm guitar: palm-muted riff + root/fifth power-chord dyads.
%% Chip mapping: lower note -> FM2, upper note -> FM4. Never more than two notes.
%% Sounding pitch, \fixed c: e = E3.

riffA = \fixed c { e8 e g e a e b a | e8 e g e d' c' b g | }

%% Low-E pedal chug: eighth-note E3 (one octave above the bass E2), under the
%% riff's moving notes — "keep an E chugging along" (Devin, 2026-12-15).
%% Polyphony keeps both voices; the pedal is muted-feel by pitch alone.
riffABar = \fixed c { e8 e g e a e b a | }
riffAE = << \riffA \fixed c { \repeat unfold 16 e8 } >>
riffABarE = << \riffABar \fixed c { \repeat unfold 8 e8 } >>

gEm = \fixed c { \repeat unfold 8 <e b>8 }
gG  = \fixed c { \repeat unfold 8 <g d'>8 }
gC  = \fixed c { \repeat unfold 8 <c g>8 }
gD  = \fixed c { \repeat unfold 8 <d a>8 }
gCD = \fixed c { \repeat unfold 4 <c g>8 \repeat unfold 4 <d a>8 }

gIntro = { \riffAE \gCD \riffABarE }
gVerse = { \gEm \gG \gEm \gD \gC \gD \gG \gEm }
gChantShout = \fixed c { <c g>4-> <c g>-> r8 <c g> <c g> <c g> | <d a>1-> | }
gChant = { \gChantShout \gC \gEm }
gBreak = { \riffAE }
gAnnouncer = << { \riffA \riffA } { s1\f\> s1*2 s1\p } >>
gTag = { \gG \gCD \gEm \fixed c { <e b>4->\tenuto r2 r4 } }

gStart    = \fixed c { <g d'>4-> r8 <g d'> <g d'>4 <g d'>8 <g d'> | <e b>4-> r r2 }
gClear    = { \gCD \fixed c { <e b>1-> } }
gGameover = \fixed c { <a e'>1 | <e b>1 }
