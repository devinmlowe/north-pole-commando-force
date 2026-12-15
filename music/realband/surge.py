"""Render a MIDI part through the Surge XT synth (VST3) with a factory patch.

pedalboard hosts the plugin headless. Surge XT has no "load patch" parameter,
so a patch is loaded by writing the plugin state: a Surge .fxp file is a
60-byte VST2 program header followed by the same "sub3" patch blob that Surge
stores as its VST3 component state. The JUCE VST3 wrapper wraps that blob in
XML, base64-encoded with JUCE's own alphabet and bit order.
"""
import os
import re
import struct
from pathlib import Path

import mido

B64 = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"

SURGE_DATA = Path(os.environ.get("NPCF_SURGE_DATA",
                                 Path.home() / "Library/Application Support/Surge XT"))


def juce_b64_encode(data: bytes) -> str:
    """JUCE MemoryBlock::toBase64Encoding: '<size>.' then 6 bits per char, LSB first."""
    v = int.from_bytes(data, "little")
    chars = [B64[(v >> (i * 6)) & 63] for i in range((len(data) * 8 + 5) // 6)]
    return f"{len(data)}." + "".join(chars)


def juce_b64_decode(text: str) -> bytes:
    size, body = text.split(".", 1)
    v = 0
    for i, c in enumerate(body):
        v |= B64.index(c) << (i * 6)
    return v.to_bytes((len(body) * 6 + 7) // 8, "little")[:int(size)]


def patch_file(name: str) -> Path:
    """'Leads/Classic Lead 1' -> the factory .fxp path; a real path passes through."""
    p = Path(name)
    if p.suffix == ".fxp" and p.exists():
        return p
    return SURGE_DATA / "patches_factory" / f"{name}.fxp"


def load_patch(plugin, name: str) -> str:
    fxp = patch_file(name).read_bytes()
    if fxp[:4] != b"CcnK" or fxp[60:64] != b"sub3":
        raise ValueError(f"not a Surge XT patch: {name}")
    xml = ('<?xml version="1.0" encoding="UTF-8"?> <VST3PluginState><IComponent>'
           + juce_b64_encode(fxp[60:]) + "</IComponent></VST3PluginState> ").encode() + b"\0"
    plugin.raw_state = b"VC2!" + struct.pack("<I", len(xml)) + xml
    # Surge queues the patch and swaps it in on the audio thread, so run a few
    # silent blocks before reading the name back or rendering notes.
    plugin([], duration=0.5, sample_rate=48000)
    got = loaded_patch_name(plugin)
    plugin.reset()
    return got


def loaded_patch_name(plugin) -> str:
    state = plugin.raw_state[8:].decode("utf-8", "replace")
    blob = juce_b64_decode(re.search(r"<IComponent>([^<]*)<", state).group(1))
    m = re.search(rb'<meta name="([^"]*)"', blob)
    return m.group(1).decode() if m else "?"


def midi_messages(path):
    """MIDI file -> [(bytes, seconds)] for pedalboard instruments."""
    out, t = [], 0.0
    for msg in mido.MidiFile(path):
        t += msg.time
        if not msg.is_meta:
            out.append((bytes(msg.bytes()), t))
    return out, t


def render(plugin_path, patch, midi_path, sample_rate, tail=3.0):
    import pedalboard
    plugin = pedalboard.load_plugin(str(plugin_path))
    got = load_patch(plugin, patch)
    want = patch_file(patch).stem.lower().replace(" ", "")
    if got.lower().replace(" ", "") != want:
        print(f"  note: patch '{patch}' reports its name as '{got}'")
    msgs, end = midi_messages(midi_path)
    audio = plugin(msgs, duration=end + tail, sample_rate=sample_rate)
    return audio, got
