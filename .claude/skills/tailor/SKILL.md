---
name: tailor
description: Tailor a resume (and optionally a bio or CV) to a job posting, with the owner's theme, emphasis, and undertone. Works on an existing application folder (including one the owner made by hand) or creates one; every claim is traced to the profile.
---

# /tailor: tailored resume for a specific role

Owner's input (may be partial): $ARGUMENTS

Follow `AGENTS.md` → "Tailoring a resume", `docs/WORKFLOW.md`, and `profile/rules.md`. In short:

1. **Find the folder first.** Run `scripts/resume status`. If a folder matches the company or role (any folder name,
   tracked or `local/`), **use it**, and run `scripts/resume status <app>` to see what the owner has already done.
   If it's missing scaffold files, run `scripts/resume init <app>` (never overwrites). Only create a new folder if none
   matches: `scripts/resume new "<Company>" "<Role>"`, adding `--local` if the owner wants it private and `--cv` if a CV was requested.
2. **Inputs.** Use what's in the folder. Put anything the owner said in chat into the files: the posting goes into
   `job-description.md` (verbatim), notes into `background.md`, direction into `brief.yaml`. If the company, role, or posting is missing
   everywhere, ask once. If theme or undertone are unset, propose them (one sentence each) and continue. If the owner asks for
   a different look, set `template:` in `brief.yaml` (`scripts/resume templates` lists them) and start from that template.
3. **Respect the owner's work.** If `resume.tex` already differs from the base template, the owner (or an earlier session)
   has edited it: build on it, and log the owner's edits as `[owner] hand edits` in the changelog. Keep `owner | asserted` claims as they are.
4. **Map the posting to facts** (requirement → ids, or GAP). Ask about the gaps that matter (the owner invited this). If the
   owner answers with new facts, add them to the profile (`approved_by` if the owner stated them; otherwise `status: draft`).
5. **Tailor `resume.tex`** with `% src:` on every claim. Write `bio.md` / `cv.tex` only if requested (or in `brief.yaml` products).
   If you don't write a CV, say the base CV applies and that `/cv` can tailor it.
6. **Verify:** `scripts/resume check <app>` (strict: 0 errors; review the guardrails), then `scripts/resume build <app>`, and confirm
   one page. If xelatex is missing, see `CLAUDE.md`.
7. **Record:** add a `CHANGELOG.md` entry tagged `[claude]` (theme, choices, cuts, requirement→fact map, gaps, questions); run
   `scripts/resume index`. Commit tracked folders only (`app(<folder>): vN, …`) and push.
8. **Reply:** folder path; theme and undertone as applied; the 3–5 strongest matches; gaps and questions; what to verify.
   Send the PDF.
