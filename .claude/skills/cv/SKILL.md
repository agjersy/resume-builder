---
name: cv
description: Tailor the multi-page CV for an application (opt-in; the CV changes less often than the resume), or update the base cv.tex when no application is named.
---

# /cv: tailored CV

Owner's input: $ARGUMENTS

Follow `AGENTS.md`, `docs/WORKFLOW.md`, and `profile/rules.md`.

1. **Target.** Run `scripts/resume status` and use the matching folder (tracked or `local/`). With no role named, edit the
   base `base/cv.tex` (log it in `base/CHANGELOG.md`). A new role with a posting: run `/tailor` with the CV included. A `status: sent`
   application gets a new version, never an in-place edit.
2. **Start from what exists:** the folder's `cv.tex` if present (the owner may have edited it), otherwise a copy of the base CV
   (`local/base/cv.tex` or `base/cv.tex`), or of the template named in `brief.yaml` (`scripts/resume templates`).
3. **Adapt rather than cut.** Change the headline, the Profile paragraph (to the theme and undertone), the order of sections,
   entries, subheads, and bullets, the stack row labels and order, and the terminology (where it's true). Keep every accomplishment
   unless the owner says to drop some, and log what was dropped. Stay consistent with the tailored resume. Every `\item` and the
   Profile get `% src:`.
4. **Update `brief.yaml`:** add `cv` to `products`, set `cv.mode: tailored`, and record `cv.changes`.
5. **Verify** with `scripts/resume check <app>` and `scripts/resume build <app>`. **Record** a `[claude]` changelog entry,
   run `scripts/resume index`, commit (tracked only), and push. **Reply** with the changes relative to the base CV.
