#!/usr/bin/env python3
"""Lint a Hermes SKILL.md against the house authoring standards.

Usage:
    python3 validate_skill.py <skill-dir|SKILL.md> [more...]

Exit 0 when there are no ERROR findings, 1 otherwise. Stdlib only.
"""

import os
import re
import sys

NAME_RE = re.compile(r"^[a-z][a-z0-9_-]*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.M)
TOKEN_RE = re.compile(r"\$\{HERMES_SKILL_DIR\}(/[A-Za-z0-9._/-]+)")
INLINE_SH_RE = re.compile(r"!`[^`]+`")
BODY_BUDGET = 24000
MAX_REFERENCES = 60

TOP_KEYS = {
    "name", "description", "version", "author", "license", "platforms",
    "metadata", "required_environment_variables", "required_credential_files",
    "prerequisites", "allowed-tools", "tags",
}
HERMES_KEYS = {
    "tags", "category", "related_skills", "requires_toolsets", "requires_tools",
    "fallback_for_toolsets", "fallback_for_tools", "config", "blueprint",
}
PLATFORMS = {"macos", "linux", "windows"}
REQUIRED_SECTIONS = ["When to Use", "Procedure", "Pitfalls", "Verification"]
SECRETISH = ("key", "token", "secret", "password", "apikey", "credential")

BAD_PATTERNS = [
    (re.compile(r"curl[^\n|]*\|\s*(ba)?sh"), "pipes curl straight into a shell"),
    (re.compile(r"\brm\s+-rf\s+(/|~|\$\w|\"?\$\{)"), "destructive rm against a root/home/variable path"),
    (re.compile(r"\beval\s+[\"'$]"), "uses eval on interpolated input"),
    (re.compile(r"\bchmod\s+777\b"), "chmod 777"),
    (re.compile(r":\s*\(\)\s*\{.*\};\s*:"), "fork bomb shape"),
]


def scalar(raw):
    s = raw.strip()
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        return [scalar(x) for x in inner.split(",")] if inner else []
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    return s


def tokenize(text):
    out = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        out.append((len(raw) - len(raw.lstrip(" ")), stripped))
    return out


def parse(lines, pos, indent):
    """Minimal YAML subset: nested maps, block lists, inline flow lists."""
    if pos < len(lines) and lines[pos][1].startswith("- "):
        items = []
        while pos < len(lines) and lines[pos][0] == indent and lines[pos][1].startswith("- "):
            body = lines[pos][1][2:].strip()
            pos += 1
            if ":" in body and body[0] not in "\"'[":
                sub = [(indent + 2, body)]
                while pos < len(lines) and lines[pos][0] > indent:
                    sub.append(lines[pos])
                    pos += 1
                value, _ = parse(sub, 0, indent + 2)
                items.append(value)
            else:
                items.append(scalar(body))
        return items, pos

    out = {}
    while pos < len(lines) and lines[pos][0] == indent:
        line = lines[pos][1]
        if line.startswith("- "):
            break
        key, sep, rest = line.partition(":")
        if not sep:
            pos += 1
            continue
        key, rest = key.strip(), rest.strip()
        pos += 1
        if rest in ("|", ">", "|-", ">-", "|+", ">+"):
            block = []
            while pos < len(lines) and lines[pos][0] > indent:
                block.append(lines[pos][1])
                pos += 1
            out[key] = "\n".join(block)
        elif rest:
            out[key] = scalar(rest)
        elif pos < len(lines) and lines[pos][0] > indent:
            out[key], pos = parse(lines, pos, lines[pos][0])
        else:
            out[key] = ""
    return out, pos


def split_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    head = text[text.find("\n") + 1:end]
    body = text[end + 4:]
    return head, body


def as_list(value):
    if isinstance(value, list):
        return value
    if value in (None, ""):
        return []
    return [value]


def check(path, add):
    skill_dir = path[:-len("/SKILL.md")] if path.endswith("SKILL.md") else path.rstrip("/")
    skill_dir = os.path.abspath(skill_dir)
    md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(md):
        add("ERROR", "no SKILL.md at %s" % md)
        return

    with open(md, "r", encoding="utf-8") as handle:
        text = handle.read()

    head, body = split_frontmatter(text)
    if head is None:
        add("ERROR", "missing --- frontmatter block at the top of SKILL.md")
        return
    try:
        meta, _ = parse(tokenize(head), 0, 0)
    except Exception as exc:  # noqa: BLE001 - lint must never crash on bad input
        add("ERROR", "frontmatter does not parse: %s" % exc)
        return

    # --- frontmatter -----------------------------------------------------
    name = meta.get("name", "")
    if not name:
        add("ERROR", "frontmatter is missing `name`")
    else:
        if not NAME_RE.match(str(name)):
            add("ERROR", "name %r must match ^[a-z][a-z0-9_-]*$" % name)
        if name != os.path.basename(skill_dir):
            add("ERROR", "name %r does not match directory %r" % (name, os.path.basename(skill_dir)))

    desc = str(meta.get("description", ""))
    if not desc:
        add("ERROR", "frontmatter is missing `description`")
    elif len(desc) > 60:
        add("ERROR", "description is %d chars, budget is 60: %r" % (len(desc), desc))
    elif desc.lower().startswith(("this skill", "a skill", "skill for", "use this")):
        add("WARN", "description restates that it is a skill instead of stating the trigger")

    version = str(meta.get("version", ""))
    if not version:
        add("WARN", "no `version` — hub installs and updates read it")
    elif not SEMVER_RE.match(version):
        add("WARN", "version %r is not semver (x.y.z)" % version)

    for key in meta:
        if key not in TOP_KEYS:
            add("WARN", "unknown top-level frontmatter key %r — verify it exists in the docs" % key)

    for plat in as_list(meta.get("platforms")):
        if plat not in PLATFORMS:
            add("ERROR", "platforms entry %r is not one of macos/linux/windows" % plat)

    hermes = meta.get("metadata", {})
    hermes = hermes.get("hermes", {}) if isinstance(hermes, dict) else {}
    if isinstance(hermes, dict):
        for key in hermes:
            if key not in HERMES_KEYS:
                add("WARN", "unknown metadata.hermes key %r" % key)
        for entry in as_list(hermes.get("config")):
            if not isinstance(entry, dict):
                add("ERROR", "metadata.hermes.config entries must be maps with `key`")
                continue
            ckey = str(entry.get("key", ""))
            if not ckey:
                add("ERROR", "a metadata.hermes.config entry has no `key`")
            if not entry.get("description"):
                add("WARN", "config %r has no `description`" % ckey)
            if any(word in ckey.lower() for word in SECRETISH):
                add("ERROR", "config %r looks like a secret — use required_environment_variables" % ckey)
        blueprint = hermes.get("blueprint")
        if isinstance(blueprint, dict) and not blueprint.get("schedule"):
            add("ERROR", "metadata.hermes.blueprint requires `schedule`")
        overlap = set(as_list(hermes.get("requires_tools"))) & set(as_list(hermes.get("fallback_for_tools")))
        overlap |= set(as_list(hermes.get("requires_toolsets"))) & set(as_list(hermes.get("fallback_for_toolsets")))
        if overlap:
            add("ERROR", "requires_* and fallback_for_* both list %s — the skill can never show" % ", ".join(sorted(overlap)))

    for entry in as_list(meta.get("required_environment_variables")):
        if not isinstance(entry, dict) or not entry.get("name"):
            add("ERROR", "every required_environment_variables entry needs a `name`")
    for entry in as_list(meta.get("required_credential_files")):
        if not isinstance(entry, dict) or not entry.get("path"):
            add("ERROR", "every required_credential_files entry needs a `path`")

    # --- body ------------------------------------------------------------
    if len(body) > BODY_BUDGET:
        add("WARN", "body is %d chars (budget ~%d) — move depth into references/" % (len(body), BODY_BUDGET))
    if not re.search(r"^#\s+\S", body, re.M):
        add("ERROR", "body has no `# Title` heading")

    headings = HEADING_RE.findall(body)
    seen = [h for h in headings if h in REQUIRED_SECTIONS]
    for section in REQUIRED_SECTIONS:
        if section not in headings:
            add("ERROR", "missing required section `## %s`" % section)
    ordered = [s for s in REQUIRED_SECTIONS if s in seen]
    if seen != ordered:
        add("ERROR", "sections out of order: got %s, expected %s" % (seen, ordered))
    if "Quick Reference" not in headings:
        add("WARN", "no `## Quick Reference` — most skills need the 80%% command table")

    for rel in TOKEN_RE.findall(body):
        target = os.path.join(skill_dir, rel.lstrip("/").rstrip(".,;:)"))
        if not os.path.exists(target):
            add("ERROR", "HERMES_SKILL_DIR path does not exist: %s" % target)

    if INLINE_SH_RE.search(body):
        add("WARN", "uses inline shell snippets — off by default and never expanded for community installs")

    noise = len(re.findall(r"(?<![\w#])#\d{2,6}\b", body)) + len(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", body))
    if noise >= 3:
        add("WARN", "%d PR/date references — rewrite incident logs as generalizable rules" % noise)

    # Scanner patterns are judged on the body, but a mention that names the pattern
    # in order to forbid it ("avoid curl | bash without a checksum") is not an
    # execution — skip matches whose 60-char left context carries a forbidding word,
    # otherwise the skill that warns about it would flag itself.
    safe_context = ("avoid", "never", "don't", "dont", "without", "scanner", "hostile", "blocked")
    for pattern, label in BAD_PATTERNS:
        for match in pattern.finditer(body):
            left = body[max(0, match.start() - 60):match.start()].lower()
            if any(word in left for word in safe_context):
                continue
            add("ERROR", "scanner-hostile pattern: %s" % label)
            break

    refs = os.path.join(skill_dir, "references")
    if os.path.isdir(refs):
        count = sum(len(files) for _, _, files in os.walk(refs))
        if count > MAX_REFERENCES:
            add("WARN", "%d reference files (keep under ~%d)" % (count, MAX_REFERENCES))

    for sub in ("scripts", "references", "templates", "examples", "assets"):
        here = os.path.join(skill_dir, sub)
        if os.path.isdir(here) and not os.listdir(here):
            add("WARN", "empty directory %s/ — delete it or fill it" % sub)


def main(argv):
    targets = argv[1:]
    if not targets:
        print(__doc__.strip())
        return 2
    failed = False
    for target in targets:
        findings = []
        check(target, lambda level, msg: findings.append((level, msg)))
        errors = sum(1 for level, _ in findings if level == "ERROR")
        print("== %s" % target)
        for level, msg in findings:
            print("  [%s] %s" % (level, msg))
        print("  %d error(s), %d warning(s)" % (errors, len(findings) - errors))
        failed = failed or errors > 0
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
