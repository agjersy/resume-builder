# Templates

Starting points for your resume, CV, and bio. Pick one, then make it yours: every template is plain LaTeX with its
palette and layout settings at the top of the file.

| id | Products | Look | Best for |
|---|---|---|---|
| `sidebar` | resume (1 page), CV (2+ pages) | Tinted left sidebar with a layered "skills stack" graphic | Technical and specialist roles with deep, layered skills |
| `classic` | resume (1 page) | Single column, centered header, ruled sections; no graphics | Any field; online portals that parse resumes (ATS) |
| `modern` | resume (1 page) | Full-width color header band, date gutter, skill tags | Product, operations, business, startup roles |

`_common/bio.md` is the two-paragraph bio used with any template. Each folder has a `preview.png` and a `template.yaml`
(name, description, page count, ATS notes, customization tips).

## Use one

```bash
scripts/resume templates                           # list (yours and the built-in ones)
scripts/resume base init --template classic        # start your base/ resume (+ CV, bio) from a template
scripts/resume new "Acme" "Analyst" --template modern   # start one application from a template instead of your base
```

Or set `template: modern` in an application's `brief.yaml` before `scripts/resume init`.

## Make your own

```bash
scripts/resume template copy modern my-modern      # copies to templates/my-modern/ (add --local to keep it private)
```

Then edit `templates/my-modern/resume.tex`: change the colors, fonts sizes, margins, section order, or building blocks. Your
template shows up in `scripts/resume templates` and works with `--template my-modern`. A template in your workspace with the
same id as a built-in one takes its place.

Rules of thumb for a new template:
- Keep a `% src:` comment line before every `\item` and the summary paragraph, so provenance checking works.
- Use `\metric{...}` for the numbers you want bold or colored.
- Find the fonts with the `\IfFileExists` block from an existing template (it searches up to four folder levels).
- A one-page resume must build to one page: `scripts/resume build <folder>` and check.
- Add a `template.yaml` and, optionally, a `preview.png` (`pdftoppm -r 40 -png -singlefile resume.pdf preview`).
