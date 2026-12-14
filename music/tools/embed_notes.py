#!/usr/bin/env python3
"""Copy build/npcf-notes.json into index.html between the NPCF-NOTES markers.

index.html must stay a single hand-written file with no build step to RUN it;
this is only a developer convenience so the embedded music always matches the
LilyPond source. Stdlib only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
notes = json.loads((ROOT / "music/build/npcf-notes.json").read_text())
# The game only needs timing and the cuts; drop the human-readable legend.
slim = {"ticksPerBeat": notes["ticksPerBeat"], "cuts": notes["cuts"]}
blob = json.dumps(slim, separators=(",", ":"))
html_path = ROOT / "index.html"
html = html_path.read_text()
pattern = re.compile(r"(/\*NPCF-NOTES-BEGIN\*/).*?(/\*NPCF-NOTES-END\*/)", re.S)
if not pattern.search(html):
    sys.exit("index.html: NPCF-NOTES markers not found")
html_path.write_text(pattern.sub(lambda m: m.group(1) + blob + m.group(2), html))
print(f"embedded {len(blob)} bytes of note data into index.html")
