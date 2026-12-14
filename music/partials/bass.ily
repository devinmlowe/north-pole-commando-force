%% Picked bass, eighth-note root pedals. Chip channel FM3. Monophonic.
%% Absolute pitch: e, = E2.

bEm = { \repeat unfold 8 e,8 }
bG  = { \repeat unfold 8 g,8 }
bC  = { \repeat unfold 8 c,8 }
bD  = { \repeat unfold 8 d,8 }
bCD = { \repeat unfold 4 c,8 \repeat unfold 4 d,8 }

bIntro = { \bEm \bEm \bCD \bEm }
bVerse = { \bEm \bG \bEm \bD \bC \bD \bG \bEm }
bChantShout = { c,4-> c,-> r8 c, c, c, | d,1-> | }
bChant = { \bChantShout \bC \bEm }
bBreak = { \bEm \bEm }
bAnnouncer = { \bEm \bEm \bEm \bEm }
bTag = { \bG \bCD \bEm e,8-> r r4 r2 }

bStart    = { g,4-> r8 g, g,4 g,8 g, | e,4-> r r2 }
bClear    = { \bCD e,1 }
bGameover = { a,,1 | e,,1 }
