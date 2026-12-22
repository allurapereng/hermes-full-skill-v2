#!/usr/bin/env python3
"""Regenerate /root/.hermes/skills-index.md from on-disk SKILL.md frontmatter.

Groups skills by top-level category, one line per skill:
- **<rel-path>** — <description>

Usage: build_skill_index.py [--out FILE] [--provenance TEXT]
"""
import argparse, os, re, time

SKILLS = os.path.expanduser('~/.hermes/skills')

def description(path):
    try:
        txt = open(path, encoding='utf-8', errors='replace').read(3000)
    except OSError:
        return ''
    if txt.startswith('---'):
        parts = txt.split('---', 2)
        if len(parts) >= 3:
            m = re.search(r'^description:\s*(.+)$', parts[1], re.M)
            if m:
                return m.group(1).strip().strip('"\'')
    m = re.search(r'^description:\s*(.+)$', txt, re.M)
    return m.group(1).strip() if m else ''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='/root/.hermes/skills-index.md')
    ap.add_argument('--provenance', default='')
    a = ap.parse_args()

    skills = []
    for root, dirs, files in os.walk(SKILLS):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        if 'SKILL.md' in files:
            rel = os.path.relpath(root, SKILLS)
            if any(p.startswith('.') for p in rel.split(os.sep)):
                continue
            skills.append((rel, description(os.path.join(root, 'SKILL.md'))))
    skills.sort(key=lambda x: x[0].lower())

    lines = [f'# SKILL INDEX — {len(skills)} skill (update {time.strftime("%Y-%m-%d %H:%M")})']
    if a.provenance:
        lines.append(a.provenance)
    lines.append('')
    cur = None
    for rel, desc in skills:
        top = rel.split('/')[0]
        if top != cur:
            cur = top
            lines.append(f'\n## {top}')
        lines.append(f'- **{rel}** — {desc[:160]}')

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'{a.out}: {len(skills)} skill, {os.path.getsize(a.out)//1024} KB')

if __name__ == '__main__':
    main()
