#!/usr/bin/env python3
"""Provenance checker for resume products.

Every claim in a product should trace back to the profile (profile/ merged with local/profile/):

  * LaTeX (resume.tex / cv.tex): each `\\item` and the summary paragraph gets a comment line just before it:
        % src: acme.rollout, acme.team-lead | adapted
    Modes after `|`: verbatim | adapted | merged | reworded | asserted.
  * Markdown (bio.md): each paragraph gets a comment just before it:
        <!-- src: acme.rollout, background/motivation.md | reworded -->
  * A claim the owner wrote by hand that isn't in the profile (yet) can be marked
        % src: owner | asserted
    It's reported as a warning, never an error, so the profile can catch up later.

Checks: every source id exists; every number in a claim appears in a cited source; guardrails of cited facts
are listed; draft facts and owner-asserted claims are flagged; banned terms are rejected (always, in every mode).

Provenance mode (see resume_lib.provenance_mode): strict (default when a profile exists), warn, or off
(default when there is no profile). Override per application with `provenance:` in brief.yaml.

Writes <folder>/provenance.md (unless mode is off) and exits non-zero on errors.

Usage: scripts/check_provenance.py <application folder | base folder> [--no-write]
"""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resume_lib import APP_ROOTS, HOME, App, load_profile as _load_merged_profile, provenance_mode, rel  # noqa: E402

MODES = {"verbatim", "adapted", "merged", "reworded", "asserted"}
OWNER_SOURCE = "owner"


def _flatten(prefix: str, obj, out: dict[str, str]):
    """Index every nested key of identity.yaml as identity.<path>, plus explicit `id` fields."""
    if isinstance(obj, dict):
        if "id" in obj:
            out[obj["id"]] = yaml.safe_dump(obj, sort_keys=False)
        for k, v in obj.items():
            _flatten(f"{prefix}.{k}", v, out)
            out.setdefault(f"{prefix}.{k}", yaml.safe_dump(v, sort_keys=False) if not isinstance(v, str) else v)
    elif isinstance(obj, list):
        for v in obj:
            _flatten(prefix, v, out)


def load_profile(prof=None):
    """Return (sources, meta, profile): id -> text for number matching, id -> accomplishment record."""
    prof = prof or _load_merged_profile()
    sources: dict[str, str] = {}
    meta: dict[str, dict] = {}
    for cid, ctx in prof.contexts.items():
        sources[f"context.{cid}"] = yaml.safe_dump(ctx, sort_keys=False)
    for a in prof.accomplishments:
        text = " ".join(str(a.get(k, "")) for k in ("cv", "resume", "dates", "role", "program"))
        text += " " + " ".join(map(str, a.get("metrics") or []))
        text += " " + str(prof.contexts.get(a.get("context"), {}).get("dates", ""))
        sources[a["id"]] = text
        meta[a["id"]] = a
    for a in prof.accomplishments:  # derived rollups inherit numbers from their parents
        for parent in a.get("derived_from") or []:
            sources[a["id"]] += " " + sources.get(parent, "")
    _flatten("identity", prof.identity, sources)
    for layer in prof.skills:
        sources[layer["id"]] = yaml.safe_dump(layer, sort_keys=False)
    sources.update(prof.background)
    return sources, meta, prof


# ----------------------------------------------------------------------------- claim extraction
@dataclass
class Claim:
    file: str
    line: int
    text: str
    srcs: list[str] = field(default_factory=list)
    mode: str | None = None


SRC_TEX = re.compile(r"^\s*%\s*src:\s*(?P<ids>[^|]*?)\s*(?:\|\s*(?P<mode>\w+))?\s*$")
SRC_MD = re.compile(r"<!--\s*src:\s*(?P<ids>[^|]*?)\s*(?:\|\s*(?P<mode>\w+))?\s*-->")


def parse_tex(path: Path) -> list[Claim]:
    """Each \\item is a claim, and so is any block that has a `% src:` line in front of it (e.g. the summary)."""
    lines = path.read_text().splitlines()
    claims: list[Claim] = []
    pending: tuple[list[str], str | None] | None = None
    cur: Claim | None = None
    in_doc = False

    def close():
        nonlocal cur
        if cur:
            claims.append(cur)
        cur = None

    for i, raw in enumerate(lines, 1):
        if "\\begin{document}" in raw:
            in_doc = True
            continue
        if not in_doc:
            continue
        m = SRC_TEX.match(raw)
        if m:
            close()
            pending = ([s.strip() for s in m["ids"].split(",") if s.strip()], m["mode"])
            continue
        stripped = re.sub(r"(?<!\\)%.*$", "", raw).strip()
        starts_item = stripped.startswith("\\item")
        ends_block = (not stripped and cur and not cur.text.lstrip().startswith("\\item")) or \
            stripped.startswith(("\\end{", "\\begin{", "\\mainsection", "\\program", "\\cvsection",
                                 "\\cventry", "\\subhead", "\\sidesection"))
        if starts_item or (ends_block and cur):
            close()
        if starts_item or (pending and stripped and not ends_block):
            cur = Claim(path.name, i, "")
            if pending:
                cur.srcs, cur.mode = pending
                pending = None
        if cur is not None and stripped:
            cur.text += " " + stripped
    close()
    return claims


def parse_md(path: Path) -> list[Claim]:
    claims: list[Claim] = []
    pending = None
    para: list[str] = []
    start = 0

    def close():
        nonlocal para, pending
        if para:
            text = " ".join(para).strip()
            if not text.startswith("#"):
                c = Claim(path.name, start, text)
                if pending:
                    c.srcs, c.mode = pending
                claims.append(c)
            pending = None
        para = []

    lines = path.read_text().splitlines()
    skip_until = 0
    if lines and lines[0].strip() == "---":  # YAML front matter
        skip_until = next((j for j in range(1, len(lines)) if lines[j].strip() == "---"), 0) + 1
    for i, raw in enumerate(lines, 1):
        if i <= skip_until:
            continue
        m = SRC_MD.search(raw)
        if m:
            close()
            pending = ([s.strip() for s in m["ids"].split(",") if s.strip()], m["mode"])
            continue
        if raw.strip().startswith("<!--"):
            continue
        if not raw.strip():
            close()
            continue
        if not para:
            start = i
        para.append(raw.strip())
    close()
    return claims


def numbers(text: str) -> set[str]:
    text = text.replace("\\,", "").replace(",", "")
    return {n.rstrip(".").lstrip("0") or "0" for n in re.findall(r"\d+(?:\.\d+)?", text)}


def plain(text: str) -> str:
    # drop layout commands whose arguments are numbers (font sizes, spacing, penalties)
    t = re.sub(r"\\[a-zA-Z]+\*?(\{[-\d.]+\s*(pt|in|em|ex|cm|mm)?\})+", " ", text)
    t = re.sub(r"\\[a-zA-Z]+\s*=\s*-?[\d.]+", " ", t)
    t = re.sub(r"\\(metric|textbf|emph|textit|medium|heavy)\{", "", t)
    t = re.sub(r"\\item|\\\w+|[{}$]", "", t)
    return re.sub(r"\s+", " ", t.replace("\\", "")).strip()


# ----------------------------------------------------------------------------- main
def check(folder: Path, write: bool = True, quiet: bool = False) -> dict:
    """Check one folder. Returns {mode, claims, errors, warnings}."""
    folder = folder.resolve()
    sources, meta, prof = load_profile()
    app = App(folder, tracked=True) if folder.parent in {r.resolve() for r in APP_ROOTS} else None
    mode = provenance_mode(app, prof)
    say = (lambda *a: None) if quiet else print

    for name, key in (("brief.yaml", "app:brief"), ("background.md", "app:background"), ("job-description.md", "app:jd")):
        if (folder / name).exists():
            sources[key] = (folder / name).read_text()

    products = [folder / n for n in ("resume.tex", "cv.tex", "bio.md") if (folder / n).exists()]
    claims: list[Claim] = []
    for f in products:
        claims += parse_md(f) if f.suffix == ".md" else parse_tex(f)
    result = {"mode": mode, "claims": len(claims), "errors": [], "warnings": []}
    if not products:
        say(f"no products (resume.tex / cv.tex / bio.md) in {folder}")
        return result

    errors: list[str] = []
    for f in products:  # banned terms: enforced in every mode
        for i, line in enumerate(f.read_text().splitlines(), 1):
            for term in prof.banned_terms:
                if term.lower() in line.lower():
                    errors.append(f"{f.name}:{i}: banned term '{term}' (see banned_terms in the profile)")

    if mode == "off":
        result["errors"] = errors
        for e in errors:
            say("ERROR  ", e)
        say(f"provenance: off ({'no profile found' if prof.empty else 'set in brief.yaml'}); "
            f"{len(claims)} claims not checked, {len(errors)} banned-term errors")
        return result

    problems, warnings, rows, guard = [], [], [], {}
    for c in claims:
        loc = f"{c.file}:{c.line}"
        if not c.srcs:
            problems.append(f"{loc}: claim has no `src:` comment: “{plain(c.text)[:80]}…”")
            continue
        if c.mode and c.mode not in MODES:
            problems.append(f"{loc}: unknown mode '{c.mode}' (use {', '.join(sorted(MODES))})")
        cited = [s for s in c.srcs if s != OWNER_SOURCE]
        if OWNER_SOURCE in c.srcs or c.mode == "asserted":
            warnings.append(f"{loc}: owner-asserted claim, not backed by the profile: “{plain(c.text)[:70]}…”")
        unknown = [s for s in cited if s not in sources]
        if unknown:
            problems.append(f"{loc}: unknown source id(s): {', '.join(unknown)}")
        if cited and OWNER_SOURCE not in c.srcs:
            pool = set().union(*(numbers(sources.get(s, "")) for s in cited))
            # small counts are allowed up to the number of cited items ("2 papers" citing two papers)
            missing = {n for n in numbers(plain(c.text)) - pool if not (n.isdigit() and 1 <= int(n) <= len(cited))}
            if missing:
                problems.append(f"{loc}: number(s) {sorted(missing)} not found in cited sources {cited}")
        for s in cited:
            a = meta.get(s)
            if a and a.get("status") == "draft":
                warnings.append(f"{loc}: cites DRAFT fact {s} (needs the owner's sign-off)")
            if a and a.get("guardrails"):
                guard[s] = a["guardrails"]
        rows.append((loc, ", ".join(c.srcs), c.mode or "—", plain(c.text)))

    if mode == "warn":
        warnings = [f"(provenance: warn) {p}" for p in problems] + warnings
    else:
        errors += problems

    try:
        rev = subprocess.run(["git", "log", "-1", "--format=%h %cs", "--", "profile/"], cwd=HOME,
                             capture_output=True, text=True).stdout.strip() or "uncommitted"
    except OSError:
        rev = "unknown"
    local_note = " + local/profile/ (private, untracked)" if any("local" in d.parts for d in prof.dirs) else ""

    used = {s for _, ids, _, _ in rows for s in ids.split(", ")}
    out = [f"# Provenance report: {folder.name}", "",
           "_Generated by `scripts/check_provenance.py`. Do not edit by hand._", "",
           f"- Mode: `{mode}`",
           f"- Profile version (last commit touching `profile/`): `{rev}`{local_note}",
           f"- Claims checked: {len(claims)}  ·  errors: {len(errors)}  ·  warnings: {len(warnings)}",
           f"- Distinct sources used: {len(used)}", ""]
    if errors:
        out += ["## Errors", ""] + [f"- {e}" for e in errors] + [""]
    if warnings:
        out += ["## Warnings", ""] + [f"- {w}" for w in warnings] + [""]
    if guard:
        out += ["## Guardrails on cited facts (check each one)", ""]
        for s, gs in guard.items():
            out += [f"- **{s}**"] + [f"  - {g}" for g in gs]
        out.append("")
    out += ["## Claim → source map", "", "| Location | Sources | Mode | Claim |", "|---|---|---|---|"]
    out += [f"| {l} | {s} | {m} | {t.replace('|', '/')} |" for l, s, m, t in rows]
    if write:
        (folder / "provenance.md").write_text("\n".join(out) + "\n")

    for e in errors:
        say("ERROR  ", e)
    for w in warnings:
        say("WARN   ", w)
    say(f"[{mode}] {len(claims)} claims, {len(errors)} errors, {len(warnings)} warnings"
        + (f" → {rel(folder / 'provenance.md')}" if write else ""))
    result.update(errors=errors, warnings=warnings)
    return result


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0
    r = check(Path(argv[0]), write="--no-write" not in argv)
    return 1 if r["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
