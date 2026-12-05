# Instructions for AI agents: resume workspace

This repository holds the owner's **data**: `profile/`, `base/`, `applications/`, and (git-ignored) `local/`. The resume
builder tool is the git submodule in `__TOOL__/`. Its instructions apply here in full:

- **Read `__TOOL__/AGENTS.md`** (the rules, the tools, the tailoring steps), then **`__TOOL__/docs/WORKFLOW.md`** (the shared
  contract). Paths they give under `docs/`, `examples/`, and the built-in `templates/` are inside `__TOOL__/`. The data
  paths (`profile/`, `base/`, `applications/`, `local/`, and your own `templates/` if any) are at this repo's root.
- **`scripts/resume` here is a wrapper** for `__TOOL__/scripts/resume`. Run every command from this repo's root exactly as the
  tool's docs show. If `__TOOL__/` is empty, the wrapper fetches it first (`git submodule update --init`).
- **`.claude/skills/`** holds copies of the tool's skills. `scripts/resume workspace sync` refreshes them, and the wrapper,
  after the builder is updated.

## Rules for a workspace

1. **Don't edit files inside `__TOOL__/`** from this repo. Tool changes belong in the builder's own repository; this repo
   only moves the submodule pointer (`git submodule update --remote __TOOL__`, then `scripts/resume workspace sync`, a
   check and build of the products, and a commit with the prefix `builder: …`).
2. **Nothing from this repo goes into the builder** (no facts, names, applications, or examples derived from them).
3. Commit prefixes here: `profile: …`, `base: …`, `app(<folder>): …`, `builder: …`, `docs: …`.
