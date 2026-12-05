# Demo workspace (fictional)

Everything here is **invented**: the person (Jordan Avery), the employers, the numbers, and the job posting. It exists so you
can try every command before you add your own data, and so CI can prove the tool works end to end.

```bash
scripts/resume --home examples/demo status
scripts/resume --home examples/demo check                # base/ (strict provenance)
scripts/resume --home examples/demo build                # base/resume.pdf
scripts/resume --home examples/demo check harbor         # the sample application
scripts/resume --home examples/demo build harbor
```

What it shows:
- `profile/`: facts with `metrics`, `guardrails`, a `status: draft` fact, a banned term, and `rules.md`.
- `base/`: a base resume (Sidebar template) and bio, every claim cited.
- `applications/2026-01-12_harbor-health_operations-manager/`: a posting, a brief that picks the **Modern** template, and a
  tailored one-page resume.

To start your own: copy the shape of `examples/demo/profile/` into `profile/` (or `local/profile/` to keep it private), then
`scripts/resume base init --template <id>` (see `scripts/resume templates`).
