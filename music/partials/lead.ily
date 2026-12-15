%% Synth lead (Kung Fury-style sawtooth). In the game cuts this staff is chip
%% channel FM1 and carries the vocal melody, so it must stay monophonic.

leadHookA = \fixed c' { b2\f e'4 d'8 b | a2. g8 e | }
leadHookB = \fixed c' { e4 g fis a | e'1 | }
leadHook  = { \leadHookA \leadHookB }

%% Guitar-squeal answer to the chant: three beats. Resolves stepwise onto A,
%% the fifth of the D chord it rings over (used to hang on B, a sixth).
leadSqueal = \fixed c' { e''16^\markup \italic "squeal!" g'' a'' b'' a''2 }

leadVerseOne = { R1*8 }
leadVerseTwo = { R1*7 \fixed c' { r2. e''16^\markup \italic "zap" b' e' b } }

leadChant    = { r1 | r4 \leadSqueal | \voxChantSing }
leadChantTwo = { r1 | r4 \leadSqueal }
leadBreak    = { \leadHookA }
leadAnnouncer = { R1*4 }
leadTag      = { \transpose c c' \voxTagSing \fixed c'' { e8-> r r4 r2 } }

%% Instrumental versions for the game cuts: the lead sings the vocal line.
leadChantInst = {
  \fixed c' { e'4\ff e' r8 d' d' e' | g'4 } \leadSqueal
  \voxChantSing
}

leadStart    = \fixed c' { g8\ff g a b a b4. | e'4-> r4 r2 }
leadClear    = \fixed c' { r8 c'\f c' c' d' d'4 d'8 | fis'8 gis'2.. }
leadGameover = \fixed c' { b8\mf b a4 g fis | e1 }
