%% Chord symbols per section (engraving only; never sent to MIDI).
%% Key: E minor, with an E-major (Picardy) lift in the final tag.

chIntro     = \chordmode { e1:m e:m c2 d e1:m }
chVerse     = \chordmode { e1:m g e:m d c d g e:m }
chChantShout = \chordmode { c1 d }
chChantSing = \chordmode { c1 e:m }
chChant     = { \chChantShout \chChantSing }
chBreak     = \chordmode { e1:m e:m }
chAnnouncer = \chordmode { e1:m e:m e:m e:m }
chTag       = \chordmode { g1 c2 d e1 e1 }

%% In-game stingers
chStart     = \chordmode { g1 e1:m }
chClear     = \chordmode { c2 d e1 }
chGameover  = \chordmode { a1:m e:m }
