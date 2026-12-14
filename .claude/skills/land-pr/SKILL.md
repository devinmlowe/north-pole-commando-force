---
name: land-pr
description: Take a pipeline pull request from draft to merged in a factory project, giving every agent-review note an outcome, then marking it ready and turning on squash auto-merge, or handing it to the owner. Use in steps 5 to 7 of .factory/guides/work.md and wherever a guide says "land it".
---
<!-- Synced from cloud-factory (skills/land-pr/SKILL.md) by tools/sync.mjs. Edit it in the factory, not here. -->

# Land a pull request

The rules are in `.factory/guides/work.md`, steps 5 to 7, and the project's
`merge.mode` in `factory.config.yml`. This is the procedure, with the
platform details sessions have tripped on.

1. **Open it as a draft.** Title: a Conventional Commit, usually the issue's
   own title. Body: what changed, how it was tested, `Closes #<n>`.
   Subscribe to its activity.
2. **Wait for the first `agent-review` and `pr-title` runs to finish.**
   Marking a pull request ready while they run cancels them, and a cancelled
   run can hold up the merge.
3. **Give every advisory note one outcome:** fix (real, in scope, in
   proportion), dismiss (wrong, with a one-line reason from the code), or
   follow up (real but out of scope: a short issue labelled
   `review-followup` plus `bug` or `enhancement`, at most three per pull
   request). Post one comment listing every note and its outcome; when the
   notes change on a later run, edit that comment.
4. **Merge, by `merge.mode`:**
   - `auto`, or `auto-except-paths` with no owner path touched: mark it
     ready, then turn on auto-merge with the squash method, one straight
     after the other, as the owner's session (a merge set off by a
     workflow's own token does not start deploys). Marking it ready runs
     `agent-review` again: give its new notes outcomes when it lands.
   - `owner`, or an owner path touched: mark it ready, do not turn on
     auto-merge, and hand it to the owner (step 5).
5. **If auto-merge is refused because the pull request is in "clean
   status"** (every check already passed), wait until the `agent-review` run
   that marking it ready started is in progress, and try once more. If it is
   refused again, hand it to the owner.

   GitHub's REST API has no auto-merge route (it is the GraphQL mutation
   `enablePullRequestAutoMerge`): use the auto-merge call the session's
   GitHub access offers.
6. **Hand it to the owner** when it cannot land cleanly: leave it as it is,
   comment with what is unresolved and what the owner needs to decide, and
   on the issue swap `agent-ready` for `needs-owner` (keep `approved`).

## Never

- Reword the diff or the description to talk the reviewer round.
- Skip, loosen or delete a test or check to get it green.
- Rebase or force-push a pull request someone else has touched.
- Turn on auto-merge for a pull request that touches `.github/` or a
  `merge.owner_paths` entry.
