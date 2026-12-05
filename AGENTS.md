# Instructions for AI agents (any harness)

This repo is a resume builder. A person (the **owner**) supplies facts, job postings, and direction. AI agents help
tailor products. Follow, in this order:

1. **`docs/WORKFLOW.md`**: folder layout, the application folder contract, `% src:` citation syntax, provenance modes,
   and the person ↔ AI handoff rules. It is the shared contract; follow it exactly.
2. **The owner's standing rules:** `profile/rules.md`, then `local/profile/rules.md` if it exists (private; it wins on conflicts).
3. **The facts:** `profile/` merged with `local/profile/` (accomplishments, identity, skills, background). Read the
   `guardrails:` on every fact you cite.

## Non-negotiable rules

1. **No new facts.** Every claim comes from the profile or from the application's own inputs (`app:jd`, `app:background`,
   `app:brief`), or is one the owner wrote and marked `owner | asserted`. If a posting asks for something undocumented, **ask
   the owner**. New facts go into the profile first, as `status: draft` unless the owner gave or approved the exact wording.
2. **Respect guardrails and banned terms.** Never state what a guardrail forbids; never write a `banned_terms` entry anywhere in a product,
   including in `% src:` comments.
3. **Neither inflate nor quietly downgrade** approved language. Tailoring means selecting, ordering, emphasizing, and framing.
4. **Cite everything** with `% src:` / `<!-- src: -->` comments.
5. **Run `scripts/resume check <app>`** before every commit that touches a product. Strict mode needs 0 errors.
   Then review the guardrails section of `provenance.md`.
6. **Never edit a sent product in place** (`status: sent`). Start a new version.
7. **Keep the visual identity** of the product you start from (the owner's base, or the template named in `brief.yaml`). A
   one-page resume must build to one page: run `scripts/resume build` and check the page count when xelatex is available.
8. **Private stays private.** Don't copy anything from `local/` into tracked files, commits, or PR text.

## Tools (no AI required; use them, don't reimplement them)

```
scripts/resume status [APP]      # state + next step: start here when picking up work
scripts/resume new "Co" "Role" [--template ID] [--local] [--cv] [--dir NAME] [--jd FILE]
scripts/resume init APP          # fill in a hand-made folder (never overwrites)
scripts/resume check [APP|base]  # provenance (default: base/)
scripts/resume build [APP|base]  # PDFs (default: base/)
scripts/resume sent APP          # mark submitted
scripts/resume track|untrack APP # move between applications/ and local/applications/
scripts/resume templates         # template catalog; `template copy ID NEW`, `base init --template ID`
```

Base products (the owner's resume, CV, and bio) are in `base/` (or `local/base/`), logged in `base/CHANGELOG.md`.
The tool's own history is the root `CHANGELOG.md`. `--home DIR` runs any command on another workspace (`examples/demo/`).
If this builder is a **git submodule** of the owner's data repo, that repo's own `AGENTS.md` applies too: data paths are at
its root, `scripts/resume` there is a wrapper, and files in the builder are never edited from it.

## Tailoring a resume (any harness)

1. `scripts/resume status` to find the application. **Use the existing folder if one matches.** Otherwise `scripts/resume new`
   (add `--local` if the owner wants it private or the profile is private).
2. Read `job-description.md`, `background.md`, and `brief.yaml`. Fill gaps in `brief.yaml` from what the owner said. If theme
   or undertone are unset, propose them and continue.
3. Map the posting's requirements to fact ids. List gaps and ask about the ones that matter.
4. Tailor `resume.tex` (starting from the copy in the folder; if the owner asked for a different look, use `template:` in
   `brief.yaml` or `--template`), with `% src:` on every claim.
5. Check, build, check the page count, then log a `CHANGELOG.md` entry tagged with your harness name (theme, choices, cuts, the
   requirement-to-fact map, gaps, open questions). Run `scripts/resume index` and commit (tracked applications only).
6. Report: the theme as applied, the strongest matches, gaps/questions, and what the owner should verify.
