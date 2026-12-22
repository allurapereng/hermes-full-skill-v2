#!/usr/bin/env python3
"""Audit the whole Hermes skill tree against the routing/shape gates.

Why a script and not a one-liner: the loader needs a description that FITS and
PARSES, and the tree degrades in seven distinct ways that each look fine to a
plain YAML check. Running this before and after any bulk pass gives the same
seven numbers both times, so a regression is visible instead of argued about.

Usage:
  python3 skill_audit.py                 # human table + write report
  python3 skill_audit.py --json          # machine output only
  python3 skill_audit.py --root DIR      # audit another tree (default ~/.hermes/skills)
  python3 skill_audit.py --out FILE      # where the markdown report goes

Exit 0 always: the numbers are the product. Gate on them in your own step
(e.g. require every counter to be 0 before declaring a pass clean).
"""
import argparse
import json
import os
import re
import sys
import time

MAX_DESC = 60
MIN_BODY = 800
MAX_BODY = 40_000

# Same exclusions the loader uses (agent/skill_utils.EXCLUDED_SKILL_DIRS). Auditing an
# archived/cached SKILL.md inflates every counter and "fixes" files that never load.
EXCLUDED_DIRS = {
    ".git", ".github", ".hub", ".archive", ".curator_backups", ".locks", ".hermes-dist",
    ".venv", "venv", "node_modules", "site-packages", "__pycache__",
    ".tox", ".nox", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}


def parse_frontmatter(text):
    """Tolerant parse: returns (dict, body, had_fence).

    Accepts a closing fence stuck to the last key ('related_skills: []---'),
    which yaml.safe_load happily accepts but which makes the loader read the
    description as '---' and the skill unselectable. We detect it explicitly.
    """
    if not text.startswith("---"):
        return {}, text, False, False
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text, True, False
    head = text[3:end]
    body = text[end + 4:]
    data = {}
    glued = False
    for line in head.splitlines():
        if line.rstrip().endswith("---"):
            glued = True
            line = line.rstrip()[:-3]
        if ":" not in line:
            continue
        # Only TOP-LEVEL keys belong to the skill's own metadata. Indented lines are
        # nested values (e.g. required_credential_files -> description: ...) and used
        # to overwrite the real description, producing a false "desc too long" hit.
        if line[:1] in (" ", "\t", "-"):
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data, body, True, glued


def audit(root):
    skills = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS and not d.startswith(".")]
        if "SKILL.md" not in files:
            continue
        path = os.path.join(dirpath, "SKILL.md")
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        fm, body, fenced, glued = parse_frontmatter(text)
        entries = set(os.listdir(dirpath))
        skills.append({
            "name": os.path.basename(dirpath),
            "category": os.path.basename(os.path.dirname(dirpath)),
            "path": path,
            "desc": fm.get("description", ""),
            "size": os.path.getsize(path),
            "body": body,
            "fenced": fenced,
            "glued": glued,
            "entries": entries,
            "dir": dirpath,
        })

    out = {
        "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "root": root,
        "skills": len(skills),
        "categories": len({s["category"] for s in skills}),
        "desc_too_long": [],
        "desc_no_period": [],
        "desc_glued_fence": [],
        "no_use_section": [],
        "no_frontmatter": [],
        "body_too_thin": [],
        "body_too_big": [],
        "orphan_support": [],
    }
    for s in skills:
        d = s["desc"]
        if not d:
            out["no_frontmatter"].append(s["name"])
        if len(d) > MAX_DESC:
            out["desc_too_long"].append([s["name"], len(d)])
        if d and not d.rstrip().endswith((".", "!", "?")):
            out["desc_no_period"].append(s["name"])
        if s["glued"]:
            out["desc_glued_fence"].append(s["name"])
        hay = (d + s["body"]).lower()
        if "when to use" not in hay and "kapan" not in hay:
            out["no_use_section"].append(s["name"])
        if s["size"] < MIN_BODY:
            out["body_too_thin"].append([s["name"], s["size"]])
        if s["size"] > MAX_BODY:
            out["body_too_big"].append([s["name"], s["size"]])
        for kind in ("references", "scripts", "templates"):
            sub = os.path.join(s["dir"], kind)
            if not os.path.isdir(sub):
                continue
            for name in sorted(os.listdir(sub)):
                if name.startswith((".", "__")):
                    continue
                if name not in s["body"]:
                    out["orphan_support"].append(f"{s['name']}/{kind}/{name}")
    return out, skills


def render_md(res):
    lines = [f"# Skill audit — {res['when']}", "",
             f"- SKILL.md: **{res['skills']}** · kategori: **{res['categories']}**", ""]
    labels = {
        "desc_too_long": "Deskripsi > 60 karakter",
        "desc_no_period": "Deskripsi tidak berakhir titik",
        "desc_glued_fence": "Fence '---' menempel baris terakhir frontmatter (skill tak terpilih router)",
        "no_use_section": "Tanpa bagian When to Use / Kapan",
        "no_frontmatter": "Tanpa description",
        "body_too_thin": "Isi < 800 B",
        "body_too_big": "Isi > 40 KB (pecah ke references/)",
        "orphan_support": "Berkas references/scripts/templates tidak disebut di SKILL.md",
    }
    for key, label in labels.items():
        items = res[key]
        lines.append(f"## {label} — {len(items)}")
        for it in items[:40]:
            if isinstance(it, list):
                lines.append(f"- `{it[0]}` ({it[1]})")
            else:
                lines.append(f"- `{it}`")
        if len(items) > 40:
            lines.append(f"- … dan {len(items) - 40} lainnya")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.hermes/skills"))
    ap.add_argument("--out", default=os.path.expanduser("~/skill-audit.md"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.root):
        print(f"root tidak ada: {args.root}", file=sys.stderr)
        return 2
    res, _skills = audit(args.root)
    counters = {k: len(res[k]) for k in res if isinstance(res[k], list)}
    payload = dict(res)
    payload["counters"] = counters

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_md(res))
    print(json.dumps({k: counters[k] for k in counters}, indent=2, ensure_ascii=False))
    print(f"skills={res['skills']} categories={res['categories']}")
    print("laporan:", args.out)
    print("gerbang: semua counter harus 0 sebelum menyebut pass bersih")
    return 0


if __name__ == "__main__":
    sys.exit(main())
