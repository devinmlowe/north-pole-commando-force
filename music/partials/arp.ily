%% Sixteenth-note synth arpeggio: the era's way to fake a sustained pad.
%% Chip channel PSG1 (square). Monophonic. \fixed c': e = E4.

aEm = \fixed c' { \repeat unfold 4 { e16 g b e' } }
aE  = \fixed c' { \repeat unfold 4 { e16 gis b e' } }
aG  = \fixed c' { \repeat unfold 4 { g16 b d' g' } }
aC  = \fixed c' { \repeat unfold 4 { c16 e g c' } }
aD  = \fixed c' { \repeat unfold 4 { d16 fis a d' } }
aAm = \fixed c' { \repeat unfold 4 { a16 c' e' a' } }
aCD = \fixed c' { \repeat unfold 2 { c16 e g c' } \repeat unfold 2 { d16 fis a d' } }

aIntro = { \aEm \aEm \aCD \aEm }
aVerse = { \aEm \aG \aEm \aD \aC \aD \aG \aEm }
aChantShout = { \aC \aD }
aChant = { \aChantShout \aC \aEm }
aBreak = { \aEm \aEm }
aAnnouncer = { \aEm \aEm \aEm \aEm }
aTag = { \aG \aCD \aE \fixed c' { gis'8 r r4 r2 } }

aStart    = { \aG \fixed c' { b8 r r4 r2 } }
aClear    = { \aCD \aE }
aGameover = { \aAm \fixed c' { e1 } }
