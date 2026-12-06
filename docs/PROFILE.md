# Profile format (schema 1)

The profile is the record of facts every product cites. It lives in `profile/` and, for private facts, `local/profile/` (merged
over `profile/`; on an id clash the local one wins). Other tools may read it. [job-scout](https://github.com/agjersy/job-scout)
does, to score job postings, and it relies only on the fields marked **(read by job-scout)**. A change that renames or removes
one of those fields raises the schema number and is noted in both changelogs.

`examples/demo/profile/` is a complete, fictional example.

## identity.yaml

| Field | Type | Notes |
|---|---|---|
| `name` | string | **(read by job-scout: private term)** |
| `email`, `phone`, `linkedin`, `location` | string | contact; email, phone, linkedin **(read by job-scout: private terms)** |
| `headline.default` | string | the title under your name; `·`, `/` or `|` separate alternatives **(read by job-scout: target titles)** |
| `headline.subtitle` | string | |
| `summary.resume`, `summary.cv` | string | |
| `education`, `certifications`, `awards`, `publications` | list of `{id, text}` | citable as `identity.<section>.<id>` |

## accomplishments.yaml

```yaml
banned_terms: [ ... ]            # never written anywhere (read by job-scout: private terms)
contexts:                        # roles and other settings; id → fields
  <id>:                          # (read by job-scout: the id is a private term unless it's a common word)
    title: ...                   # (read by job-scout: a target title when search.yaml has none)
    org: ...                     # (read by job-scout: private term)
    location: ...
    dates: ...
    summary: ...
accomplishments:
  - id: <context>.<slug>         # (read by job-scout: matched_facts)
    context: <context id>
    status: approved | draft     # (read by job-scout: only approved facts are matched)
    use: background              # optional: never in products (job-scout skips these too)
    cv: ...                      # approved CV wording
    resume: ...                  # optional shorter wording
    metrics: [ ... ]             # numbers the checker allows when this fact is cited
    tags: [ ... ]                # topics, hyphenated (read by job-scout: matched against posting text)
    guardrails: [ ... ]          # what must never be claimed about this fact
    approved_by: owner           # optional
```

## skills.yaml

```yaml
stack:
  - id: skills.<layer>           # citable id
    layer: Leadership
    short: ...                   # one-line summary for the sidebar
    items: [ ... ]               # (read by job-scout: skill terms; text in parentheses is ignored)
```

## background/*.md and rules.md

Free text. `background/` holds context the owner wants considered (motivation, stories); `rules.md` holds standing rules for
every product. job-scout reads neither.
