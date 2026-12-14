# .factory-local/

This project's overlays on the factory's guides. A session reads the
factory guide first, then the overlay of the same task, so an overlay holds
only what is particular to this project. Copy the ones you need from
`.factory/templates/factory-local/`; a task without an overlay follows the
factory guide alone.

| File | Overlays | Holds |
|---|---|---|
| `work.md` | `.factory/guides/work.md` | what to read first, domain rules, extra Nevers |
| `triage.md` | `.factory/guides/triage-deep.md` | what to read first, kinds of issue never approved |
| `dispatch.md` | `.factory/guides/dispatch.md` | rarely needed: extra Nevers |
| `docs-audit.md` | `.factory/guides/docs-audit.md` | what is in scope, checked against what, page conventions |
| `retro.md` | `.factory/guides/retro-project.md` | rarely needed: extra losses to count |
| `learnings.md` | every guide | local facts the project retro decided stay here |

An overlay may only add restrictions. It never relaxes a factory "Never",
a label rule or a limit (`.factory/FLEET.md`). The project retro may change
the steps and "Read first" lists here, under its weekly limits; the "Never"
sections are the owner's, and `agent-review` will not pass a change to one.
