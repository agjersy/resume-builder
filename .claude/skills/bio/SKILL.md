---
name: bio
description: Write a short two-paragraph biography of the owner, either general-purpose (base/bio.md) or tailored to an application folder, with every paragraph traced to profile facts.
---

# /bio: two-paragraph biography

Owner's input: $ARGUMENTS

Follow `AGENTS.md`, `docs/WORKFLOW.md`, and `profile/rules.md` (it may set pronouns, person, or tone: follow it exactly; if
it sets no pronouns, use the owner's name or they/them, never a guessed gender).

Target: an application (find it with `scripts/resume status`) → `<folder>/bio.md`, tuned to its `brief.yaml` (theme,
undertone, `bio.audience`, `bio.person`). Otherwise the base bio, `base/bio.md` (log it in `base/CHANGELOG.md`). Honor any audience, person, tone, or length the owner gives,
and record it in the front matter.

```markdown
---
audience: <who reads it>
person: third        # third | first
tone: <undertone>
version: vN
---
<!-- src: id, id, ... | reworded -->
Paragraph 1: who the owner is professionally, the defining work and its stakes.

<!-- src: id, id, ... | reworded -->
Paragraph 2: range and depth (earlier career, methods, publications, education), then a personal note and, if tailored,
what draws the owner to this work.
```

The starting layout is `templates/_common/bio.md` (or the owner's `base/bio.md`).

Rules: about 150–220 words in prose. Use only profile facts (`background/` and the application's inputs for motivation).
Respect guardrails and banned terms. Run `scripts/resume check <folder or .>` (0 errors), log a `[claude]` changelog entry,
commit (tracked only), and push.
