# Workflow: the shared contract for people and AI harnesses

Everything about an application lives in **files**, never only in a chat. A person, Claude Code, or any other AI
harness can do any step, stop at any point, and the next one picks up from what's on disk. `scripts/resume status <app>`
shows anyone (human or AI) what exists and what the next step is.

## 1. Where things live (and what gets tracked)

| | Tracked in git | Private (git-ignored) |
|---|---|---|
| Profile (facts about you) | `profile/` | `local/profile/` |
| Applications | `applications/<folder>/` | `local/applications/<folder>/` |
| Base products (yours) | `base/resume.tex`, `base/cv.tex`, `base/bio.md` | `local/base/…` |
| Your own templates | `templates/<id>/` | `local/templates/<id>/` |

These paths are relative to the **workspace**: the folder given with `scripts/resume --home DIR` (or `RESUME_HOME`); else the
nearest folder, from the current directory up, that has `profile/` or `base/`; else the repo that holds the builder as a
submodule; else the builder's own root. The tool itself (`scripts/`, the built-in `templates/`, `fonts/`) always comes from
the builder. The recommended setup keeps your data in **your own private repo** with the builder as a git submodule in
`builder/` (`scripts/resume workspace init`; see the README). There, `scripts/resume` is a wrapper with the same commands.
`examples/demo/` is a complete fictional workspace.

- **`local/` is never committed.** It mirrors the tracked layout, and every tool reads both places.
- **The profile is merged.** `local/profile/` is layered over `profile/`, and on an id clash the private entry wins. You can keep
  everything tracked (the default here), keep some facts private, or keep the whole profile private.
- **A profile is optional.** With no profile anywhere, provenance checking switches off automatically. Building, status, and
  the application workflow all keep working.
- **Where a new application starts:** a copy of your base product (`local/base/` wins over `base/`). With `--template <id>` (or
  `template:` in `brief.yaml`), it starts from that template instead. With no base at all, it starts from the default template
  (`sidebar`). `scripts/resume templates` lists the choices; `scripts/resume base init --template <id>` creates `base/`.
- **Templates are yours to change.** `scripts/resume template copy <id> <new-id>` makes an editable copy; workspace templates are
  listed alongside the built-in ones and win on an id clash. See `templates/README.md`.
- **Moving an application:** `scripts/resume untrack <app>` moves it to `local/` and stops tracking it; `scripts/resume track <app>`
  moves it back. Earlier commits still contain anything that was tracked before.
- `applications/INDEX.md` lists tracked applications only.

## 2. The application folder contract

An application is **any folder** under `applications/` or `local/applications/` whose name doesn't start with `_` or `.`.
Any folder name works (e.g. `acme`), but the **standard name** is `YYYY-MM-DD_company_role`: the date the folder was
started, then the company and a short role, each lowercase with hyphens inside and underscores between (e.g.
`2026-01-12_harbor-health_operations-manager`). `scripts/resume new` uses it by default. **Every file is
optional**: tools report what's missing instead of failing.

| File | Kind | Written by | Purpose |
|---|---|---|---|
| `job-description.md` | input | owner | The posting, verbatim |
| `background.md` | input | owner | Recruiter notes, company intel, your own answers. Free-form |
| `brief.yaml` | input | owner or AI | Company, role, theme, emphasis, undertone, template, products, provenance mode, status |
| `resume.tex` / `cv.tex` | product | either | Tailored LaTeX. Starts as a copy of your base product (or of a template) |
| `bio.md` | product | either | Two-paragraph bio |
| `*.pdf` | build output | `scripts/resume build` | Commit the PDF you send |
| `provenance.md` | generated | `scripts/resume check` | Claim → source map. Don't hand-edit |
| `CHANGELOG.md` | log | either | Version history, each entry tagged `[owner]` or `[claude]` (or another harness name) |

Ways to start a folder (they all end up in the same place):
- `scripts/resume new "Company" "Role" [--template ID] [--local] [--cv] [--jd posting.txt] [--dir my-folder-name]`
- Make the folder yourself and drop in `job-description.md` (and anything else). `scripts/resume init <app>` later adds
  whatever is missing without overwriting anything.
- Ask an AI harness (`/tailor` in Claude Code). It uses the existing folder if one matches.

## 3. Lifecycle

1. **Inputs:** posting → `job-description.md`; notes → `background.md`; direction → `brief.yaml` (all optional except the posting).
2. **Tailor:** edit `resume.tex` (and `cv.tex`/`bio.md` if wanted). By hand, by AI, or both.
3. **Check:** `scripts/resume check <app>`. Fix errors; read the guardrails listed in `provenance.md`.
4. **Build:** `scripts/resume build <app>` (or run `xelatex resume.tex` inside the folder; the fonts are found automatically).
5. **Log & commit:** add a `CHANGELOG.md` entry; commit (tracked applications only).
6. **Send:** `scripts/resume sent <app>` sets `status: sent` and `sent_on` and logs it. After that, changes are a new version.

## 4. Citing sources (`% src:`)

Put a comment directly before every `\item` and every summary paragraph (in `bio.md`, before every paragraph):

```latex
% src: bw.wms-rollout, bw.team-lead | merged
\item Led a warehouse management system rollout ...
% src: owner | asserted
\item Something you know is true that isn't in the profile yet.
```

```markdown
<!-- src: bw.pick-accuracy, background/motivation.md | reworded -->
```

- Valid ids: accomplishment ids, `context.<id>`, `identity.<key>`, `skills.<id>`, `background/<file>.md`, `app:brief`,
  `app:background`, `app:jd`, and `owner`.
- Modes: `verbatim | adapted | merged | reworded | asserted`.
- **`owner | asserted` is for people writing by hand.** It's a warning, never an error, so you can write freely and promote the
  fact into the profile later (or have an AI do it).

Provenance modes (`provenance:` in `brief.yaml`): `strict` (default when a profile exists) fails on unsourced or unknown
claims and on numbers not found in the cited facts; `warn` reports the same problems without failing; `off` skips the
checks (default with no profile). **Banned terms** (`banned_terms:` in the profile) are enforced in every mode.

## 5. Handoff rules (person ↔ AI)

- **Files are the state.** Anything decided in a chat goes into `brief.yaml`, `background.md`, or `CHANGELOG.md`.
- **Pick up, don't restart.** An AI must use an existing folder as-is (any name), fill only what's missing or asked for, and
  never re-scaffold or rename it.
- **The owner's edits win.** Before changing a product, an AI compares it with the last commit (or with its own last
  `CHANGELOG.md` entry, for private folders). It records the owner's hand edits in the changelog (`[owner] hand edits: …`) and never
  silently reverts them.
- **Owner-asserted claims** are respected as written. An AI may offer to add them to the profile (as `status: draft` until the owner
  approves the wording) but must not delete them.
- **Private stays private.** Nothing from `local/` goes into tracked files, commit messages, PR descriptions, or `INDEX.md`, and
  an AI never runs `git add -f` on it.
- **Status line:** after any session, `scripts/resume status <app>` should be accurate. Leave the `CHANGELOG.md` entry saying
  what's done and what's open.
