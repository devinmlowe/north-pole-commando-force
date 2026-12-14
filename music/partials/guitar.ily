%% Distorted rhythm guitar: palm-muted riff + root/fifth power-chord dyads.
%% Chip mapping: lower note -> FM2, upper note -> FM4. Never more than two notes.
%% Sounding pitch, \fixed c: e = E3.

riffA = \fixed c { e8 e g e a e b a | e8 e g e d' c' b g | }
riffABar = \fixed c { e8 e g e a e b a | }

gEm = \fixed c { \repeat unfold 8 <e b>8 }
gG  = \fixed c { \repeat unfold 8 <g d'>8 }
gC  = \fixed c { \repeat unfold 8 <c g>8 }
gD  = \fixed c { \repeat unfold 8 <d a>8 }
gCD = \fixed c { \repeat unfold 4 <c g>8 \repeat unfold 4 <d a>8 }

gIntro = { \riffA \gCD \riffABar }
gVerse = { \gEm \gG \gEm \gD \gC \gD \gG \gEm }
gChantShout = \fixed c { <c g>4-> <c g>-> r8 <c g> <c g> <c g> | <d a>1-> | }
gChant = { \gChantShout \gC \gEm }
gBreak = { \riffA }
gAnnouncer = << { \riffA \riffA } { s1\f\> s1*2 s1\p } >>
gTag = { \gG \gCD \gEm \fixed c { <e b>8-> r r4 r2 } }

gStart    = \fixed c { <g d'>4-> r8 <g d'> <g d'>4 <g d'>8 <g d'> | <e b>4-> r r2 }
gClear    = { \gCD \fixed c { <e b>1-> } }
gGameover = \fixed c { <a e'>1 | <e b>1 }
