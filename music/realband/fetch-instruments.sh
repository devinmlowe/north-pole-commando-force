#!/bin/bash
# Fetch the sample libraries and build sfizz_render for the realistic-band
# render. Everything lands outside the repo, in $NPCF_INSTRUMENTS
# (default ~/Music/npcf-instruments), about 1.2 GB. Safe to re-run.
# Every library is CC0; sfizz is BSD-2-Clause. See PLAYBOOK.md for licenses.
set -euo pipefail
LIB="${NPCF_INSTRUMENTS:-$HOME/Music/npcf-instruments}"
mkdir -p "$LIB/bin"
cd "$LIB"

# name|repository|pinned commit
LIBS="
electric-guitar-FSBS-direct|https://github.com/freepats/electric-guitar-FSBS-direct.git|4c1d54601836c3e1a262b0bb0f3dea0c0a881ad3
karoryfer.big-rusty-drums|https://github.com/sfzinstruments/karoryfer.big-rusty-drums.git|f07ce00df34a46b6b08375be56fe116cf15782bc
karoryfer.growlybass|https://github.com/sfzinstruments/karoryfer.growlybass.git|4f483268fc66b5a6d5781d421c0d11b8d08d3fc6
"
for row in $LIBS; do
  IFS='|' read -r name url rev <<<"$row"
  if [ ! -d "$name/.git" ]; then
    git clone --quiet "$url" "$name"
  fi
  git -C "$name" fetch --quiet origin "$rev" 2>/dev/null || true
  git -C "$name" -c advice.detachedHead=false checkout --quiet "$rev"
  echo "ok  $name @ ${rev:0:8}"
done

# Guitar cabinet impulse responses by David Fau Casquel, CC BY 3.0
# (archive.org/details/ImpulseResponses, mirrored on musical-artifacts.com).
IR_SHA=269b833b7808392e941dd7042354a44b3623ff51ed20dfe4625f06edefeac42a
if [ ! -f ir/dfc/Axhom.wav ]; then
  mkdir -p ir
  curl -sSL -o ir/dfc.zip https://musical-artifacts.com/artifacts/156/ImpulseResponses.zip
  echo "$IR_SHA  ir/dfc.zip" | shasum -a 256 -c --quiet
  unzip -q -o ir/dfc.zip -d ir/dfc
fi
echo "ok  cabinet IRs"

# VSCO 2 Community Edition is 2.3 GB; only the sleigh bells are needed.
if [ ! -d VSCO-2-CE/.git ]; then
  git clone --quiet --filter=blob:none --sparse https://github.com/sgossner/VSCO-2-CE.git
fi
git -C VSCO-2-CE sparse-checkout set --no-cone '/LICENSE' '/README.md' '/Percussion/Sleighbells_*'
git -C VSCO-2-CE -c advice.detachedHead=false checkout --quiet 440300901dfe9275fd84e0b7763af1f8443ae62e
echo "ok  VSCO-2-CE (sleigh bells only)"

# sfizz_render: the offline SFZ renderer. No prebuilt macOS binary exists,
# so build it from source (needs cmake and the Xcode command-line tools).
if [ ! -x bin/sfizz_render ]; then
  SRC="$LIB/src/sfizz"
  if [ ! -d "$SRC/.git" ]; then
    git clone --quiet --recursive https://github.com/sfztools/sfizz.git "$SRC"
  fi
  git -C "$SRC" -c advice.detachedHead=false checkout --quiet abb54b14410a760375cd9c8c2f9d9cced3a67b80
  git -C "$SRC" submodule update --init --recursive --quiet
  cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DSFIZZ_JACK=OFF \
    -DSFIZZ_RENDER=ON -DPLUGIN_LV2=OFF -DPLUGIN_VST3=OFF -DPLUGIN_AU=OFF \
    -DPLUGIN_PUREDATA=OFF -DSFIZZ_SHARED=OFF >/dev/null
  cmake --build "$SRC/build" -j8 --target sfizz_render >/dev/null
  cp "$SRC/build/library/bin/sfizz_render" bin/
fi
echo "ok  bin/sfizz_render"

# Surge XT (GPL-3.0) synth for the lead and arp. The official installer is a
# system-wide pkg that needs sudo, so unpack it instead: the VST3 goes to
# $LIB/plugins and the factory patches to the per-user Surge XT data folder.
SURGE_VER=1.3.4
SURGE_SHA=b56e8d51a8dc2382ae668c9ff4e96bae38dbd452af4e584d5a5ef50ab2d09b07
SURGE_DATA="$HOME/Library/Application Support/Surge XT"
if [ ! -d "$LIB/plugins/Surge XT.vst3" ] || [ ! -d "$SURGE_DATA/patches_factory" ]; then
  mkdir -p "$LIB/dl" "$LIB/plugins"
  DMG="$LIB/dl/surge-xt-macOS-$SURGE_VER.dmg"
  [ -f "$DMG" ] || curl -sSL -o "$DMG" \
    "https://github.com/surge-synthesizer/releases-xt/releases/download/$SURGE_VER/surge-xt-macOS-$SURGE_VER.dmg"
  echo "$SURGE_SHA  $DMG" | shasum -a 256 -c --quiet
  MNT="$(mktemp -d)"
  hdiutil attach -nobrowse -readonly -mountpoint "$MNT" "$DMG" >/dev/null
  rm -rf "$LIB/dl/surge-x"
  /usr/sbin/pkgutil --expand-full "$MNT"/*.pkg "$LIB/dl/surge-x" >/dev/null
  hdiutil detach "$MNT" >/dev/null
  rm -rf "$LIB/plugins/Surge XT.vst3"
  cp -R "$LIB/dl/surge-x/Surge_XT_VST3.pkg/Payload/Surge XT.vst3" "$LIB/plugins/"
  mkdir -p "$SURGE_DATA"
  cp -R "$LIB/dl/surge-x/Surge_XT_Resources.pkg/Payload/"* "$SURGE_DATA/"
fi
echo "ok  Surge XT $SURGE_VER"
