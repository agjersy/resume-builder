# Changelog: the resume builder (tool)

The tool's history: scripts, templates, docs, and AI-harness instructions. Your own products keep their history in
`base/CHANGELOG.md` and in each application's `CHANGELOG.md`.

## v2.2 (2026-12-06)
- **job-scout integration** (the optional job search tool, a separate repo):
  - `scripts/resume workspace init --with job-scout` adds it as a second submodule next to `builder/`, with a `scripts/jobs`
    wrapper, its skills, and short sections in the workspace's `AGENTS.md` and `CLAUDE.md`. `workspace sync` refreshes them.
  - `scripts/resume new --lead <lead>` starts an application from a job-scout lead: company, role, posting URL, `lead:` in
    `brief.yaml`, and the posting as `job-description.md`. The lead is marked shortlisted and linked to the folder.
  - `scripts/resume sent` marks the linked lead `applied`.
- `docs/PROFILE.md`: the profile format (schema 1), including the fields other tools may read.
- `brief.yaml` gains an optional `lead:` field.

## v2.1 (2026-12-05)
- **Use the builder as a git submodule** of a private data repo. `scripts/resume workspace init` sets one up: a wrapper
  `scripts/resume`, `AGENTS.md` and `CLAUDE.md` that point to the builder's, copies of the skills, a `.gitignore`, a `fonts`
  link, and `profile/` and `applications/` folders. It never overwrites. `workspace sync` refreshes the wrapper and skills
  after a submodule update.
- The workspace is found automatically: `--home`/`RESUME_HOME`, else the nearest folder from the current directory up with
  `profile/` or `base/`, else the repo containing the builder, else the builder itself.
- `LICENSE` (MIT) names the copyright holder.

## v2.0 (2026-12-05)
- **Workspaces.** Your data (`profile/`, `applications/`, `base/`, `local/`) lives in a workspace, by default the repo root.
  `scripts/resume --home DIR` (or `RESUME_HOME=DIR`) points every command at another one.
- **`base/`.** Your base resume, CV, and bio moved from the repo root into `base/` (private alternative: `local/base/`).
  `scripts/resume check` and `build` default to `base`.
- **Template catalog** in `templates/`: `sidebar` (resume + CV), `classic` (single column, ATS-friendly), `modern` (header band,
  skill tags), plus a shared `bio.md`. Each has a `template.yaml` and a `preview.png`.
  - `scripts/resume templates` lists them; `scripts/resume template copy <id> <new>` makes your own editable copy in
    `templates/<new>/` (or `local/templates/` with `--local`); your templates are listed alongside the built-in ones.
  - `scripts/resume base init --template <id>` starts `base/` from a template.
  - `scripts/resume new ... --template <id>` (and `template:` in `brief.yaml`) starts one application from a template instead of
    your base.
- **Fictional demo workspace** in `examples/demo/` (a generic operations-management persona): profile, base, and one sample
  application on the Modern template, all passing strict provenance.
- Fonts are found from one more folder level (for workspaces like `examples/demo/applications/<folder>/`).
- Removed the deprecated `scripts/new_application.py` alias.
- `scripts/export_public DEST`: allowlisted export of the tool for a public repository, with a leak scan built at run time from
  your profile, applications, and git authors (plus `local/export-denylist.txt`), then a demo check and build.
- MIT `LICENSE` for the tool (fonts stay under the SIL OFL).

## v1.1 (2026-12-04)
- Standard application folder names: `YYYY-MM-DD_company_role`; generated names cut at word boundaries.

## v1.0 (2026-12-03)
- `scripts/resume` CLI (`new`, `init`, `status`, `check`, `build`, `sent`, `track`/`untrack`, `index`), the provenance checker
  (`% src:` citations, number matching, guardrails, banned terms, strict/warn/off modes), the private `local/` workspace,
  harness-neutral instructions (`AGENTS.md`, `docs/WORKFLOW.md`), Claude Code skills, and bundled Inter fonts.
