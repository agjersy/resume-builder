# Resume builder

A version-controlled resume builder. Keep **one record of facts**, then produce a **tailored resume, CV, and two-paragraph
bio** for each job, with a theme, emphasis, and undertone you choose. Do it by hand, with Claude Code, or with any other AI tool,
and switch between them at any point. All state lives in files, and every claim can be traced back to a fact.

## Three ways to work (mix freely)

| You are… | You do… |
|---|---|
| **A power user** | Make a folder in `applications/`, drop in `job-description.md`, edit `resume.tex`, and run `scripts/resume check` / `build`. No AI needed |
| **Using Claude Code** | `/tailor`, `/bio`, `/cv`, `/revise`. Claude continues from whatever is already in the folder |
| **Using another AI tool** | Point it at `AGENTS.md`. Same rules, same CLI, same files |

`scripts/resume status <app>` tells anyone, human or AI, what's done and what the next step is.

## Quick start

```bash
scripts/resume --home examples/demo status          # look around the fictional demo first
scripts/resume --home examples/demo build harbor     # build its sample application

scripts/resume templates                             # pick a look: sidebar, classic, modern (or your own)
scripts/resume base init --template classic          # start your base resume/CV/bio in base/
# add your facts to profile/ (copy the shape of examples/demo/profile/), then:
scripts/resume new "Acme" "Operations Manager"       # one folder per job; tailor its resume.tex
scripts/resume check acme && scripts/resume build acme
```

## Layout

```
profile/            facts about you: accomplishments.yaml, identity.yaml, skills.yaml, background/, rules.md
base/               your base resume.tex, cv.tex, bio.md (+ CHANGELOG.md); applications start from copies
applications/       one folder per job; any folder name works; INDEX.md is generated
templates/          the template catalog (sidebar, classic, modern); add your own with `template copy`
local/              PRIVATE, git-ignored mirror: local/profile/, local/applications/, local/base/, local/templates/
examples/demo/      a complete fictional workspace to try everything on
fonts/              Inter (SIL OFL), found automatically by every .tex
scripts/resume      the CLI          docs/WORKFLOW.md  the shared contract          AGENTS.md  AI instructions
```

`profile/`, `base/`, `applications/`, and `local/` form your **workspace**. It is the repo root unless you pass
`--home DIR` (or set `RESUME_HOME`), which is how the demo works.

## Keep your data in a private repo (recommended)

Use this builder as a **git submodule** of your own private repository. Your facts and resumes stay in your repo; tool updates
come from here, and nothing personal ever lands in the builder.

```bash
mkdir my-resume && cd my-resume && git init
git submodule add https://github.com/agjersy/resume-builder builder
builder/scripts/resume workspace init      # wrapper scripts/resume, AGENTS.md, CLAUDE.md, skills, .gitignore, profile/
scripts/resume base init --template sidebar
# add your facts to profile/ (copy the shape of builder/examples/demo/profile/), then commit and push to a PRIVATE remote
```

From then on, run `scripts/resume …` in your repo exactly as this README shows. Clone it with `git clone --recurse-submodules`
(or just run `scripts/resume`, which fetches `builder/` if it's empty).

Update the builder whenever you like; your repo pins the version you last tested:

```bash
git submodule update --remote builder && scripts/resume workspace sync    # sync refreshes the wrapper and skills
scripts/resume check base && scripts/resume build base                    # confirm nothing changed
git commit -am "builder: update"
```

**Job search (optional):** add [job-scout](https://github.com/agjersy/job-scout), which finds US postings that fit your
profile and keeps the leads private: `builder/scripts/resume workspace init --with job-scout`, then `scripts/jobs init`. A lead
becomes an application with `scripts/resume new --lead <lead>`.

Prefer one repo? Clone this one and add `profile/`, `base/`, and `applications/` at its root; everything works the same.

## Templates

| | `sidebar` | `classic` | `modern` |
|---|---|---|---|
| Preview | ![sidebar](templates/sidebar/preview.png) | ![classic](templates/classic/preview.png) | ![modern](templates/modern/preview.png) |
| Products | resume, CV | resume | resume |
| ATS-friendly | partly | yes | mostly |

Every template is plain LaTeX with its palette and layout at the top. Copy one to customize it
(`scripts/resume template copy modern my-look`); see [`templates/README.md`](templates/README.md).

## Privacy: track as much or as little as you like

| Setup | How |
|---|---|
| Track everything | `profile/` + `base/` + `applications/` |
| Keep applications private | `scripts/resume new … --local`, or `scripts/resume untrack <app>` for an existing one |
| Keep some facts private | Put them in `local/profile/accomplishments.yaml` (merged over `profile/`) |
| Keep your whole profile private | Put it all in `local/profile/` (and your base products in `local/base/`) |
| No profile at all | Just build. Provenance checking switches off automatically |

Nothing in `local/` is ever committed, listed in `applications/INDEX.md`, or written into a tracked file.

## CLI

```bash
scripts/resume status [APP]                  # what exists, what's missing, next step
scripts/resume new "Company" "Role" [--template ID] [--local] [--cv] [--jd posting.txt] [--dir NAME]
scripts/resume new --lead LEAD               # start from a job-scout lead
scripts/resume init APP [--template ID]      # add missing files to a folder you made by hand (never overwrites)
scripts/resume check [APP | base | DIR]      # provenance check → provenance.md (default: base)
scripts/resume build [APP | base | DIR]      # PDFs via XeLaTeX (default: base)
scripts/resume sent APP                      # mark as submitted
scripts/resume track | untrack APP           # move between applications/ and local/applications/
scripts/resume index                         # refresh applications/INDEX.md
scripts/resume templates                     # list templates
scripts/resume template copy ID NEW [--local]   # your own editable copy of a template
scripts/resume base init [--template ID]     # create base/ from a template
scripts/resume workspace init [--with job-scout] | sync   # set up / refresh a private repo that holds this builder as a submodule
# any command: --home DIR to use another workspace
```

APP can be a path, a folder name, or any unique part of the folder name, company, or role (e.g. `acme`).
You can also build directly: `cd applications/<app> && xelatex resume.tex`.

Requires Python 3 with PyYAML and XeLaTeX (TeX Live or MacTeX), or upload the `.tex` and `fonts/` to Overleaf and compile with XeLaTeX.

## Provenance

Each claim in a product carries an invisible source comment: `% src: <fact ids> | verbatim|adapted|merged|reworded|asserted`.
The checker rejects unsourced claims, unknown ids, **numbers that don't appear in the cited facts**, and banned terms. It also lists the
guardrails on each cited fact. Writing by hand? Mark a claim `% src: owner | asserted`: it's a warning, not an error, until the fact
is added to the profile. Per application, set `provenance: strict | warn | off` in `brief.yaml`. Details: `docs/WORKFLOW.md`.

## License

MIT (see [`LICENSE`](LICENSE)) for the code, templates, and docs. The bundled Inter fonts are under the SIL Open Font License
(`fonts/LICENSE.txt`). Your own profile, base products, and applications are yours; the license doesn't cover them.
