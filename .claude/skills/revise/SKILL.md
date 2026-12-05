---
name: revise
description: Revise an existing tailored application or base product (wording, emphasis, tone), or record the owner's hand edits, as a new logged version with provenance re-checked. Also adds new facts to the profile.
---

# /revise: new version of an existing product

Owner's input: $ARGUMENTS

Follow `AGENTS.md`, `docs/WORKFLOW.md`, and `profile/rules.md`.

1. **Find the target** with `scripts/resume status` (tracked or `local/`), or the base products in `base/` (logged in `base/CHANGELOG.md`). If it's
   `status: sent`, say so and make a new version (the sent PDF stays in history).
2. **Pick up the owner's work.** Diff against the last commit (tracked), or against what the last `[claude]` changelog entry
   describes (private). Log any hand edits as `[owner] hand edits: …`. Don't undo them. If an edit introduces a fact that isn't in
   the profile, leave it marked `owner | asserted` and offer to add it to the profile.
3. **Make the change** and keep the `% src:` comments current. Run `scripts/resume check <app>` (0 errors in strict mode; review the
   guardrails) and `scripts/resume build <app>` (confirm the page count).
4. **Record:** bump the version in the folder's `CHANGELOG.md` (`vN.M+1` for edits, `vN+1` for a new direction) with a `[claude]` entry;
   update `brief.yaml` if the direction changed; run `scripts/resume index`. Commit (tracked only) and push. Summarize the diff.

## Adding a fact to the profile
Use a new stable id, context, `cv:` wording, metrics, tags, and guardrails. Use `approved_by: <owner>, <date>` when the owner
stated the fact directly; otherwise `status: draft`. Private facts go in `local/profile/accomplishments.yaml`. Commit tracked
profile changes as `profile: add <id>`.
