%% Drums. Up voice = hats, sleigh bells (tambourine), crash -> chip PSG noise.
%% Down voice = kick, snare, toms -> chip FM6 in DAC (8-bit PCM) mode.

upBeat  = \drummode { \repeat unfold 8 <hh tamb>8 }
upCrash = \drummode { <cymc tamb>8 \repeat unfold 7 <hh tamb>8 }
upFill  = \drummode { hh8 hh hh hh r2 }
upZap   = \drummode { \repeat unfold 6 <hh tamb>8 cymc4 }
downBeat = \drummode { bd4 sn bd8 bd sn4 }
downFill = \drummode { bd4 sn8 sn sn16 sn sn sn tomh tomh toml toml }
downZap  = \drummode { bd4 sn bd8 bd <bd sn>4 }

drIntroUp   = { \upCrash \upBeat \upBeat \upFill }
drIntroDown = { \downBeat \downBeat \downBeat \downFill }

drVerseUp   = { \upCrash \repeat unfold 6 \upBeat \upFill }
drVerseDown = { \repeat unfold 7 \downBeat \downFill }
drVerseTwoUp   = { \upCrash \repeat unfold 6 \upBeat \upZap }
drVerseTwoDown = { \repeat unfold 7 \downBeat \downZap }

%% "Chanted by kids with snare drum hits": snare doubles the shout rhythm.
drShoutUp   = \drummode { <cymc tamb>4 tamb r8 tamb tamb tamb | <cymc tamb>1 }
drShoutDown = \drummode { sn4 sn r8 sn sn sn | <bd sn>4 r4 \repeat unfold 8 sn16 }
drChantUp   = { \drShoutUp \upCrash \upBeat }
drChantDown = { \drShoutDown \downBeat \downFill }

drBreakUp   = { \upCrash \upBeat }
drBreakDown = { \downBeat \downFill }

drAnnouncerUp   = { \repeat unfold 4 \upBeat }
drAnnouncerDown = { \repeat unfold 4 \downBeat }

drTagUp   = { \upCrash \upBeat \upCrash \drummode { <cymc tamb>8 r r4 r2 } }
drTagDown = { \downBeat \downBeat \downBeat \drummode { bd8 r r4 r2 } }

drStartUp     = \drummode { \repeat unfold 8 tamb8 | cymc4 r r2 }
drStartDown   = { \downFill \drummode { bd4 r r2 } }
drClearUp     = { \upBeat \drummode { cymc1 } }
drClearDown   = { \downBeat \drummode { bd4 r r2 } }
drGameoverUp  = \drummode { r1 | cymc1 }
drGameoverDown = \drummode { bd4 r sn r | bd1 }
