"""Shared paths and loaders for the resume builder.

Two roots (no configuration file needed):

  TOOL  the repo that holds the tool: scripts/, templates/, fonts/, docs/
  HOME  the workspace that holds YOUR data. Found in this order:
          1. RESUME_HOME (or `scripts/resume --home DIR`), e.g. the fictional demo in examples/demo/;
          2. the nearest folder at or above the current directory that has a profile/ or base/ folder;
          3. the folder that contains TOOL, if it has one (the tool used as a git submodule, e.g. <workspace>/builder/);
          4. TOOL itself (the tool and your data in one repo).
        A private repo that uses the tool as a submodule is set up with `scripts/resume workspace init`.

Inside HOME (every part is optional):

  profile/                   tracked profile
  local/profile/             private profile (git-ignored); merged over profile/, local wins on id clashes
  applications/<any>/        tracked applications
  local/applications/<any>/  private applications (git-ignored)
  base/                      your base products: resume.tex, cv.tex, bio.md (+ CHANGELOG.md)
  local/base/                private base products (used instead of base/)
  templates/<id>/            your own templates (added to, or overriding, the tool's templates/)

An application is any folder under an applications root whose name doesn't start with "_" or ".".
Every file in it is optional; tools report what is missing instead of failing.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

TOOL = Path(__file__).resolve().parent.parent
ROOT = TOOL                                   # backwards-compatible name for the tool root


def is_workspace(d: Path) -> bool:
    return (d / "profile").is_dir() or (d / "base").is_dir()


def _home() -> Path:
    h = os.environ.get("RESUME_HOME")
    if h:
        return Path(h).expanduser().resolve()
    try:
        cwd = Path.cwd().resolve()
    except OSError:
        cwd = TOOL
    for d in (cwd, *cwd.parents):
        if is_workspace(d):
            return d
    return TOOL.parent if is_workspace(TOOL.parent) else TOOL


HOME = _home()
LOCAL = HOME / "local"
PROFILE_DIRS = [HOME / "profile", LOCAL / "profile"]          # later entries override earlier ones
APP_ROOTS = [HOME / "applications", LOCAL / "applications"]
BASE_DIRS = [LOCAL / "base", HOME / "base"]                   # first hit wins
TEMPLATE_ROOTS = [LOCAL / "templates", HOME / "templates", TOOL / "templates"]   # first hit wins (dedup if HOME == TOOL)
DEFAULT_TEMPLATE = "sidebar"
INPUT_FILES = ("brief.yaml", "job-description.md", "background.md")
PRODUCT_FILES = ("resume.tex", "cv.tex", "bio.md")


def rel(p: Path) -> str:
    """Path for display: relative to HOME (or TOOL) when possible."""
    p = Path(p).resolve()
    for r in (HOME, TOOL):
        if p.is_relative_to(r):
            return str(p.relative_to(r)) or "."
    return str(p)


# ----------------------------------------------------------------------------- applications
@dataclass
class App:
    path: Path
    tracked: bool

    @property
    def name(self) -> str:
        return self.path.name

    def brief(self) -> dict:
        f = self.path / "brief.yaml"
        if not f.exists():
            return {}
        try:
            return yaml.safe_load(f.read_text()) or {}
        except yaml.YAMLError:
            return {}

    def company(self) -> str:
        return str(self.brief().get("company") or "").strip() or _guess_company(self.name)

    def role(self) -> str:
        return str(self.brief().get("role") or "").strip()

    def rel(self) -> str:
        return rel(self.path)


def _guess_company(folder: str) -> str:
    """Best-effort company name from a hand-made folder name such as '3dec26_acme_data_analyst'."""
    parts = [p for p in re.split(r"[_]+", folder) if p]
    parts = [p for p in parts if not re.match(r"^(\d{4}-\d{2}-\d{2}|\d{1,2}[a-z]{3}\d{2,4}|\d+)$", p, re.I)]
    return parts[0].replace("-", " ").upper() if parts else folder


def find_apps(include_local: bool = True) -> list[App]:
    apps = []
    for root in APP_ROOTS:
        if not root.exists() or (root.is_relative_to(LOCAL) and not include_local):
            continue
        for d in sorted(root.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")):
                apps.append(App(d, tracked=not d.is_relative_to(LOCAL)))
    return apps


def resolve_app(query: str) -> App:
    """Accept a path, an exact folder name, or a unique case-insensitive substring of folder/company/role."""
    p = Path(query)
    for cand in (p, HOME / p):
        if cand.is_dir() and (cand.resolve().parent in {r.resolve() for r in APP_ROOTS}):
            cand = cand.resolve()
            return App(cand, tracked=not cand.is_relative_to(LOCAL.resolve()))
    apps = find_apps()
    exact = [a for a in apps if a.name == query]
    if exact:
        return exact[0]
    q = query.lower()
    hits = [a for a in apps if q in a.name.lower() or q in a.company().lower() or q in a.role().lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise SystemExit(f"no application matches '{query}'. Try: scripts/resume status")
    raise SystemExit(f"'{query}' matches several applications: " + ", ".join(a.rel() for a in hits))


def base_product(name: str) -> Path | None:
    """The owner's base product (local/base/<name> wins over base/<name>)."""
    for d in BASE_DIRS:
        if (d / name).exists():
            return d / name
    return None


@dataclass
class Template:
    id: str
    path: Path
    meta: dict

    @property
    def name(self) -> str:
        return str(self.meta.get("name") or self.id)

    def file(self, name: str) -> Path | None:
        """A product file of this template, falling back to templates/_common/<name> (e.g. bio.md)."""
        if (self.path / name).exists():
            return self.path / name
        for root in TEMPLATE_ROOTS:
            if (root / "_common" / name).exists():
                return root / "_common" / name
        return None

    def products(self) -> list[str]:
        return [n for n in PRODUCT_FILES if (self.path / n).exists()]


def list_templates() -> list[Template]:
    seen: dict[str, Template] = {}
    for root in dict.fromkeys(r.resolve() for r in TEMPLATE_ROOTS if r.exists()):
        for d in sorted(root.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")) and d.name not in seen:
                meta = yaml.safe_load((d / "template.yaml").read_text()) if (d / "template.yaml").exists() else {}
                seen[d.name] = Template(d.name, d, meta or {})
    return list(seen.values())


def get_template(tid: str) -> Template:
    for t in list_templates():
        if t.id == tid:
            return t
    raise SystemExit(f"no template '{tid}'. Available: " + ", ".join(t.id for t in list_templates()))


def template(name: str, choice: str | None = None) -> Path | None:
    """Where a new tailored copy of <name> starts from.

    With a template `choice`, that template's file. Otherwise the owner's base product if there is one,
    falling back to the default template.
    """
    if choice:
        f = get_template(choice).file(name)
        if f:
            return f
    b = base_product(name)
    if b:
        return b
    try:
        return get_template(DEFAULT_TEMPLATE).file(name)
    except SystemExit:
        return None


# ----------------------------------------------------------------------------- profile (merged)
@dataclass
class Profile:
    accomplishments: list[dict]
    contexts: dict
    identity: dict
    skills: list[dict]
    background: dict[str, str]      # "background/<file>.md" -> text
    banned_terms: list[str]
    rules: list[Path]               # rules.md files, in precedence order
    dirs: list[Path]                # profile dirs that exist

    @property
    def empty(self) -> bool:
        return not (self.accomplishments or self.identity or self.skills or self.background)


def _read_yaml(path: Path):
    return yaml.safe_load(path.read_text()) if path.exists() else None


def _merge_dict(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge_dict(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_profile() -> Profile:
    accs: dict[str, dict] = {}
    contexts: dict = {}
    identity: dict = {}
    skills: dict[str, dict] = {}
    background: dict[str, str] = {}
    banned: list[str] = []
    rules: list[Path] = []
    dirs = [d for d in PROFILE_DIRS if d.exists()]
    for d in dirs:
        acc = _read_yaml(d / "accomplishments.yaml") or {}
        contexts.update(acc.get("contexts") or {})
        for a in acc.get("accomplishments") or []:
            accs[a["id"]] = a
        banned += [str(b) for b in acc.get("banned_terms") or []]
        identity = _merge_dict(identity, _read_yaml(d / "identity.yaml") or {})
        for layer in (_read_yaml(d / "skills.yaml") or {}).get("stack") or []:
            skills[layer["id"]] = layer
        for md in sorted((d / "background").glob("*.md")):
            if md.name.lower() != "readme.md":
                background[f"background/{md.name}"] = md.read_text()
        if (d / "rules.md").exists():
            rules.append(d / "rules.md")
    return Profile(list(accs.values()), contexts, identity, list(skills.values()), background,
                   sorted(set(banned)), rules, dirs)


# ----------------------------------------------------------------------------- provenance mode
PROVENANCE_MODES = ("strict", "warn", "off")


def provenance_mode(app: App | None, profile: Profile) -> str:
    """strict = unsourced claims are errors; warn = reported only; off = skipped.

    Default: strict when a profile exists, off when there is no profile at all.
    An application can override with `provenance: strict|warn|off` in its brief.yaml.
    """
    if app is not None:
        m = str(app.brief().get("provenance") or "").strip().lower()
        if m in PROVENANCE_MODES:
            return m
    return "off" if profile.empty else "strict"
