#!/usr/bin/env python3
"""ds_audit.py — auditor pemborosan token (DeepSeek/agent). Mode: static | trace | fix."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("cl100k_base")
except Exception:
    _ENC = None

SEV_W = {"CRITICAL": 4.0, "HIGH": 3.0, "MEDIUM": 2.0, "LOW": 1.0}
SKIP = {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
        ".next", "vendor", "target", ".mypy_cache", ".pytest_cache", "coverage"}
CODE = {".py", ".ts", ".js", ".mjs", ".cjs", ".tsx", ".jsx", ".go", ".rb", ".php", ".java"}
PROMPT = {".md", ".txt", ".prompt", ".jinja", ".jinja2", ".tmpl", ".yaml", ".yml"}
TEXT = CODE | PROMPT

PRICE = {
    ("deepseek-flash", "offpeak"): (0.003, 0.15, 0.60),
    ("deepseek-flash", "peak"): (0.006, 0.30, 1.20),
    ("deepseek-v4-pro", "offpeak"): (0.022, 0.66, 1.98),
    ("deepseek-v4-pro", "peak"): (0.044, 1.32, 3.96),
}


def est(s: str) -> int:
    return len(_ENC.encode(s)) if _ENC else max(1, math.ceil(len(s) / 3.6))


def cost(model: str, hit: float, miss: float, out: float, peak_share: float) -> float:
    total = 0.0
    for p, w in ((PRICE[(model, "offpeak")], 1 - peak_share), (PRICE[(model, "peak")], peak_share)):
        total += (hit * p[0] + miss * p[1] + out * p[2]) / 1_000_000 * w
    return total


@dataclass
class Rule:
    id: str
    title: str
    severity: str
    why: str
    fix: str
    kind: str = "regex"
    pattern: str = ""
    exts: tuple = ()
    tokens: float = 10.0
    autofix: bool = False
    out_side: bool = False


@dataclass
class Finding:
    rule_id: str
    title: str
    severity: str
    path: str
    line: int
    tokens: float
    why: str
    fix: str
    autofix: bool
    out_side: bool = False
    snippet: str = ""

    @property
    def score(self) -> float:
        return SEV_W[self.severity] * self.tokens * (3.0 if self.out_side else 1.0)


RULES = [
    Rule("G01", "System prompt terlalu panjang", "CRITICAL",
         "Dibayar setiap request; 800+ token hampir selalu bisa dipangkas 40-60%.",
         "Pindahkan instruksi kondisional ke tool/section sesuai tahap.", kind="file", exts=tuple(PROMPT), tokens=1),
    Rule("G02", "Paragraf duplikat", "MEDIUM", "Kalimat sama terkirim berkali-kali.", "Hapus salinan. SAFE.",
         kind="custom", autofix=True),
    Rule("G03", "json.dumps indentasi", "MEDIUM", "indent menambah 20-30% token JSON.",
         'separators=(",", ":"). SAFE.', autofix=True, tokens=20, pattern=r"json\.dumps\([^)\n]*indent\s*="),
    Rule("G17", "Whitespace berlebih", "LOW", "Newline berturut tetap dibayar.", "Kolaps. SAFE.", autofix=True,
         tokens=12, pattern=r"(\n[ \t]*\n[ \t]*\n[ \t]*\n|[ \t]+$)"),
    Rule("G13", "Boilerplate", "LOW", "Frasa template tanpa efek.", "Hapus.", tokens=6,
         pattern=r"(?i)(you are a helpful assistant|as an ai language model|it is important to note that|harap diperhatikan bahwa)"),
    Rule("G14", "Tanpa batas verbositas", "MEDIUM", "Tanpa batas, model default panjang.",
         '"Maksimal N kalimat / hanya JSON / tanpa preamble."', kind="custom", out_side=True, tokens=180),
    Rule("G05", "max_tokens tidak dibatasi", "HIGH", "Tanpa cap, output bisa membengkak 2-3x.",
         "Cap per jenis panggilan.", kind="custom", out_side=True, tokens=300),
    Rule("G08", "Baca file utuh tanpa slice", "HIGH", "Ribuan token untuk satu baris yang dicari.",
         "Grep dulu, baca rentang baris.", kind="custom", tokens=1200),
    Rule("G16", "Log prompt penuh", "LOW", "Ribuan baris per panggilan.", "Log hash + token + 200 char.",
         tokens=5, pattern=r"(print|logger\.(info|debug))\(\s*(prompt|messages|system)"),
]


def walk(root: Path):
    for p in root.rglob("*"):
        if p.is_file() and not any(x in SKIP for x in p.parts) and p.suffix.lower() in TEXT:
            try:
                if p.stat().st_size <= 400_000:
                    yield p, p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                pass


def ln(t: str, i: int) -> int:
    return t.count("\n", 0, i) + 1


def scan(rel: str, text: str, ext: str, all_text: str) -> list[Finding]:
    out: list[Finding] = []
    total = est(text)
    for r in RULES:
        if r.exts and ext not in r.exts:
            continue
        if r.kind == "regex":
            for m in re.finditer(r.pattern, text, re.M):
                out.append(Finding(r.id, r.title, r.severity, rel, ln(text, m.start()), r.tokens,
                                   r.why, r.fix, r.autofix, r.out_side,
                                   text[m.start(): m.start() + 80].replace("\n", " ⏎ ")))
        elif r.kind == "file" and total >= 800:
            out.append(Finding(r.id, r.title, r.severity, rel, 1, float(total - 500), r.why, r.fix,
                               r.autofix, r.out_side, f"{total} token"))
    if ext in PROMPT:
        seen = set()
        for i, para in enumerate(re.split(r"\n\s*\n", text)):
            k = re.sub(r"\s+", " ", para).strip().lower()
            if len(k) > 60:
                if k in seen:
                    out.append(Finding("G02", "Paragraf duplikat", "MEDIUM", rel, i + 1, est(para) * 0.9,
                                       "Duplikat.", "Hapus.", True, False, para[:70]))
                seen.add(k)
        if total > 150 and not re.search(r"(?i)(maksimal|max(imum)?\s+\d+\s*(kata|kalimat|words|lines)|ringkas|brief|hanya json)", text):
            out.append(Finding("G14", "Tanpa batas verbositas", "MEDIUM", rel, 1, 180,
                               "Tanpa batas.", "Beri batas.", False, True, "prompt tanpa batas"))
    if ext in CODE:
        if re.search(r"messages\.(append|extend)\(", text) and not re.search(r"(\[-\d+:|trim_|max_messages|window|summariz|budget)", text):
            out.append(Finding("G04", "Riwayat tanpa pembatas", "HIGH", rel, 1, 400,
                               "Konteks tumbuh linear.", "keep_last + ringkas.", False, False, "messages.append"))
        if re.search(r"(chat\.completions\.create|responses\.create)", text):
            if not re.search(r"max_tokens|max_output_tokens", text):
                out.append(Finding("G05", "max_tokens tidak dibatasi", "HIGH", rel, 1, 300,
                                   "Output membengkak.", "Cap.", False, True, "tanpa max_tokens"))
            if not re.search(r"response_format|json_schema", text):
                out.append(Finding("G11", "Output tanpa skema JSON", "MEDIUM", rel, 1, 150,
                                   "Parse gagal + retry.", "response_format.", False, False, "tanpa skema"))
        for m in re.finditer(r"(read_text\(\)|readFileSync\([^)]*\)|\.read\(\))", text):
            if "[:" not in text[max(0, m.start() - 120): m.end() + 120]:
                out.append(Finding("G08", "Baca file utuh tanpa slice", "HIGH", rel, ln(text, m.start()),
                                   1200, "Ribuan token.", "Slice.", False, False, "read() penuh"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["static", "trace", "fix"])
    ap.add_argument("target")
    ap.add_argument("--min-severity", default="LOW", choices=SEV_W)
    ap.add_argument("--top", type=int, default=50)
    ap.add_argument("--model", default="deepseek-flash")
    ap.add_argument("--runs-per-day", type=int, default=200)
    ap.add_argument("--peak-share", type=float, default=0.4)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--json")
    a = ap.parse_args()

    if a.mode == "fix":
        src = Path(a.target)
        dst = src.with_name(src.name + ".audited")
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP))
        n = 0
        for p, t in walk(dst):
            new = re.sub(r"[ \t]+$", "", t, flags=re.M)
            new = re.sub(r"\n{3,}", "\n\n", new)
            if p.suffix.lower() in CODE and "json.dumps" in new:
                new = "\n".join(re.sub(r"indent\s*=\s*\d+", 'separators=(",", ":")', l) for l in new.splitlines())
            if new != t:
                p.write_text(new, encoding="utf-8")
                n += 1
        print(f"Salinan: {dst} — {n} file.")
        return

    if a.mode == "trace":
        rows = []
        for line in Path(a.target).read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
        if not rows:
            sys.exit("trace kosong")
        hit = sum(int(r.get("prompt_cache_hit_tokens", 0)) for r in rows)
        miss = sum(int(r.get("prompt_cache_miss_tokens", r.get("prompt_tokens", 0))) for r in rows)
        out = sum(int(r.get("completion_tokens", 0)) for r in rows)
        print(f"Cache hit: {hit:,} ({hit / max(1, hit + miss):.1%}) | miss: {miss:,} | output: {out:,}")
        print(f"Biaya: ${cost(a.model, hit, miss, out, a.peak_share):.4f}")
        return

    root = Path(a.target)
    files = list(walk(root))
    all_text = "\n".join(t for _, t in files)
    f: list[Finding] = []
    for p, t in files:
        f.extend(scan(str(p.relative_to(root)), t, p.suffix.lower(), all_text))
    f = [x for x in f if SEV_W[x.severity] >= SEV_W[a.min_severity]]
    f.sort(key=lambda x: x.score, reverse=True)
    f = f[: a.top]
    tin = sum(x.tokens for x in f if not x.out_side)
    tout = sum(x.tokens for x in f if x.out_side)
    now = cost(a.model, 0, tin, tout, a.peak_share) * a.runs_per_day * a.days
    print(f"# Audit — {a.target} · {datetime.now():%Y-%m-%d %H:%M} · {a.model}\n")
    by = {s: sum(1 for x in f if x.severity == s) for s in SEV_W}
    print(f"Temuan: {len(f)} (CRIT {by['CRITICAL']}, HIGH {by['HIGH']}, MED {by['MEDIUM']}, LOW {by['LOW']})")
    print(f"Potensi hemat: {tin:,.0f} input + {tout:,.0f} output token per run · proyeksi ${now:,.2f}/{a.days} hari\n")
    print("| # | Sev | Rule | Lokasi | Tok/run | Auto | Perbaikan |")
    print("|---|-----|------|--------|---------|------|-----------|")
    for i, x in enumerate(f, 1):
        print(f"| {i} | {x.severity} | {x.rule_id} {x.title} | `{x.path}:{x.line}` | {x.tokens:,.0f}{'o' if x.out_side else ''} | {'YA' if x.autofix else '-'} | {x.fix} |")
    if a.json:
        Path(a.json).write_text(json.dumps([asdict(x) for x in f], indent=2))
    if by["CRITICAL"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
