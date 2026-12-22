#!/usr/bin/env python3
"""Merge an external skill pack into a Hermes skills directory.

Policy: copy-new / backup-then-upgrade / identical-keep / NEVER delete.
Skips curator runtime meta (hidden dirs/files, .bundled_manifest, .hub, .usage.json*).

Usage: merge_skill_pack.py <src_skills_dir> <dst_skills_dir> [--backup-root DIR]
"""
import argparse, filecmp, os, shutil, sys, time

SKIP_NAMES = {'.bundled_manifest', '.curator_ledger.jsonl', '.curator_state', '.hub',
              '.usage.json', '.usage.json.lock', '.locks', '.archive', '.curator_backups'}

def skill_dirs(base):
    out = []
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        if 'SKILL.md' in files:
            rel = os.path.relpath(root, base)
            if any(p.startswith('.') or p in SKIP_NAMES for p in rel.split(os.sep)):
                continue
            out.append(rel)
    return sorted(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--backup-root', default=os.path.expanduser('~/.hermes/backup'))
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    if not os.path.isdir(a.src) or not os.path.isdir(a.dst):
        sys.exit('src/dst bukan directory')

    src_skills = skill_dirs(a.src)
    dst_skills = set(skill_dirs(a.dst))
    new_dirs = [s for s in src_skills if s not in dst_skills]
    merge_dirs = [s for s in src_skills if s in dst_skills]
    print(f'source={len(src_skills)} destination={len(dst_skills)} '
          f'new={len(new_dirs)} merge={len(merge_dirs)}')

    stamp = time.strftime('%Y%m%d-%H%M')
    bak = os.path.join(a.backup_root, 'skills-pre-import-' + stamp)
    stats = {'new': 0, 'upgraded': 0, 'kept': 0}
    backed_up = 0

    # Copy-new AND merge in ONE depth-ordered pass. Copytree() on a skill dir that
    # CONTAINS a nested skill (e.g. security/bug-bounty/references/src-hunter/SKILL.md)
    # copies the child too, then the child's own turn hits FileExistsError -> the whole
    # merge aborts half-done. Shallow-first + per-file copy + dirs_exist_ok avoids it.
    ordered = sorted(set(src_skills), key=lambda p: (p.count(os.sep), p))
    for rel in ordered:
        s_dir, d_dir = os.path.join(a.src, rel), os.path.join(a.dst, rel)
        is_new = rel not in dst_skills
        if is_new:
            if not a.dry_run: print(f'  + skill {rel}')
        for root, dirs, files in os.walk(s_dir):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            relroot = os.path.relpath(root, s_dir)
            droot = d_dir if relroot == '.' else os.path.join(d_dir, relroot)
            for f in files:
                if f.startswith('.') or f in SKIP_NAMES: continue
                s_f = os.path.join(root, f)
                d_f = os.path.join(droot, f)
                if not os.path.exists(d_f):
                    stats['new'] += 1
                    if not a.dry_run:
                        os.makedirs(droot, exist_ok=True); shutil.copy2(s_f, d_f)
                elif not filecmp.cmp(s_f, d_f, shallow=False):
                    stats['upgraded'] += 1
                    if not a.dry_run:
                        bdir = os.path.join(bak, rel) if relroot == '.' else os.path.join(bak, rel, relroot)
                        os.makedirs(bdir, exist_ok=True); shutil.copy2(d_f, os.path.join(bdir, f))
                        shutil.copy2(s_f, d_f)
                    backed_up += 1
                else:
                    stats['kept'] += 1
        if is_new and not a.dry_run and ordered.index(rel) % 25 == 0:
            print(f'  ... {ordered.index(rel)}/{len(ordered)}')

    total = sum(1 for r, d, fs in os.walk(a.dst) if 'SKILL.md' in fs)
    print(f"file: baru={stats['new']} upgrade={stats['upgraded']} identik={stats['kept']}")
    print(f'total SKILL.md: {total}')
    if backed_up and not a.dry_run: print(f'backup: {bak}')

if __name__ == '__main__':
    main()
