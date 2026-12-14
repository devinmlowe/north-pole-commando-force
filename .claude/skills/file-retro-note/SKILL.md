---
name: file-retro-note
description: File the session's retro note at the end of a pipeline task run (work, triage, dispatch, docs audit), in the fleet's v1 format with a local-or-fleet scope. Use as the last step of any task guide in .factory/guides/.
---
<!-- Synced from cloud-factory (skills/file-retro-note/SKILL.md) by tools/sync.mjs. Edit it in the factory, not here. -->

# File a retro note

The full rules are in `.factory/guides/retro-notes.md`. This is the
procedure.

1. **Decide whether to write.** Skip it if the run found nothing to do, or
   was quiet: ended `done` as its guide intends, nothing retried or failed,
   nobody else touched its pull request, and nothing to suggest. When unsure,
   write it.
2. **Find the factory version:** `git -C .factory rev-parse --short HEAD`
   (in the factory repo itself, `git rev-parse --short HEAD`).
3. **Pick the guide and step** that was missing, unclear or wrong, as a path
   and step number: `guides/work.md#6`, `.factory-local/work.md#build`, or
   `none`.
4. **Guess the scope** (the project retro decides it):
   - `local`: the cause is this project's overlay, commands, code or docs.
   - `fleet`: the cause is a factory guide or script, or GitHub or Claude
     Code behaviour any project would hit.
   - `unsure`: say why in the last line.
5. **Write the body** in this shape, under 15 lines below the header:

   ```
   <!-- retro-note v1
   project: <owner/name>
   task: work            # work | triage | dispatch | docs-audit
   factory: <short sha>
   guide: guides/work.md#6
   scope: fleet          # local | fleet | unsure
   ended: handed-to-owner  # done | handed-to-owner | needs-info | parked | blocked
   -->
   **On:** #61, PR #125
   - **Went well:** ...
   - **Cost time or went wrong:** ...
   - **The guide:** the step that was missing, unclear or wrong, and what you did instead
   - **One change:** ...
   - **Why this scope:** one line
   ```

6. **Open it with both labels in the same call**, so the first read never
   triages it:

   ```sh
   gh api repos/<owner>/<repo>/issues -f title='retro-note: work on #61: handed to the owner' \
     -F body=@note.md -f 'labels[]=retro-note' -f 'labels[]=no-pipeline'
   ```

7. Leave it alone afterwards: no edits, labels or closing.

## Never

- Put an issue's text, a diff, a log or anything secret in a note.
- Open a note about a note, or make a note a sub-issue or a blocker.
- Add `scope:local` or `scope:fleet` yourself. The project retro does.
