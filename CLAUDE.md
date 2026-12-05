# Resume builder: Claude Code

@AGENTS.md

The shared contract is `docs/WORKFLOW.md`, and the owner's standing rules are in `profile/rules.md`. Both are
harness-neutral, so a person, Claude Code, or another AI tool can hand work back and forth through the files alone.

## Claude Code specifics

- **Skills:** `/tailor` (tailored resume, plus bio or CV on request), `/bio`, `/cv` (opt-in CV tailoring), `/revise` (new
  version, or record the owner's hand edits). Each one is a thin wrapper over `scripts/resume` and the rules above.
- **Start every application task with `scripts/resume status`.** If the owner already made or partly filled a folder,
  continue from it. Never create a second folder for the same job.
- **Changelog entries** you write are tagged `[claude]`. Entries tagged `[owner]` are the owner's; never rewrite them.
- **Commit prefixes:** `profile: …`, `base: …`, `app(<folder>): …`, `tooling: …`, `docs: …`. Commit only tracked paths;
  never `git add -f local/`.
- **Base products** (`base/resume.tex`, `base/cv.tex`, `base/bio.md`) are versioned in `base/CHANGELOG.md` (vX.Y). The root
  `CHANGELOG.md` is the tool's own history (`tooling:` commits).
- **Templates:** `scripts/resume templates` lists them; honor `template:` in `brief.yaml`. To try anything without real data, use
  `scripts/resume --home examples/demo …` (a fictional workspace).
- **Verifying the build here:** if `xelatex` is missing in the container, it can be installed (`texlive-xetex`,
  `texlive-latex-extra`, `texlive-fonts-recommended`). The fonts are in `fonts/`. Always confirm a one-page resume is one page.
