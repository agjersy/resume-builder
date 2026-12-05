# My resume workspace

My resume data (profile, base resume/CV/bio, applications), built with the resume builder in `__TOOL__/` (a git submodule).

```bash
git clone --recurse-submodules <this repo>       # or, after a plain clone: git submodule update --init
scripts/resume status                            # every builder command, run on this workspace
```

Update the builder: `git submodule update --remote __TOOL__ && scripts/resume workspace sync`, then check and build, and
commit the new pointer (`builder: …`). The builder's docs are in `__TOOL__/README.md`.
