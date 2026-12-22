# Full Agent + Bot Project Backup

Periodic "brain dump" — back up the entire Hermes agent state (skills, memory, persona, config) plus all running bot project source code into a single archive for off-VPS storage.

## What to Include

| Component | Path | Notes |
|-----------|------|-------|
| Active skills | `.hermes/skills/` | All curator-managed + custom skills |
| Cached/legacy skills | `.hermes/cache/documents/extracted_hermes/.hermes/skills/` | Skills from previous zip imports — may have 100+ unique entries not in active dir |
| Memory | `.hermes/memories/` | MEMORY.md + USER.md |
| Persona | `.hermes/SOUL.md` | BREACH v3.0 or whatever persona is active |
| Config | `.hermes/config.yaml` | Model/provider/tool config |
| Skills index | `.hermes/skills-index.md` | Custom skill inventory |
| Bot projects | `/root/<bot-name>/` | All PM2-managed bot source code |

## What to Exclude

```
node_modules/  venv/  __pycache__/  .next/  logs/  *.pyc  *.db  *.db-journal  .git/
```

These are runtime/build artifacts that bloat the archive 10-100x and can be regenerated.

## Discovering All Bot Directories

Use PM2's JSON output to find every bot's working directory:

```bash
pm2 jlist 2>/dev/null | python3 -c "
import json,sys
procs = json.loads(sys.stdin.read())
for p in procs:
    name = p.get('name','?')
    cwd = p.get('pm2_env',{}).get('pm_cwd','?')
    print(f'{name:20s} cwd={cwd}')
"
```

This is more reliable than `ls -d /root/*-bot/` because bot directories may have non-standard names (e.g., `yessah-monitor`, `clockin-sniper`, `pools-monitor`, `9router`, `keuangan-teknisi`).

## Backup Command

### MUST use `zip`, NOT `tar` (Windows Compatibility)

Operator downloads the backup to a Windows PC. **`tar.gz` files cannot be opened normally on Windows** — the OS doesn't recognize the format even with a `.zip` extension. Always use the `zip` utility:

```bash
# Install zip if missing (common on minimal VPS)
apt-get install -y zip

# Create ZIP archive (preserves folder structure, openable on Windows/Mac/Linux)
cd /root && zip -r /root/W2E_Agent_<Month>.zip \
  .hermes/skills/ \
  .hermes/memories/ \
  .hermes/SOUL.md \
  .hermes/config.yaml \
  .hermes/skills-index.md \
  .hermes/cache/documents/extracted_hermes/.hermes/skills/ \
  <bot-dir-1>/ \
  <bot-dir-2>/ \
  -x "*/node_modules/*" "*/__pycache__/*" "*/venv/*" "*/.next/*" "*/logs/*" "*.pyc" "*.db" "*.db-journal" "*/.git/*"
```

**CRITICAL**: 
- `zip -x` exclusion patterns use `*/pattern/*` format (different from `tar --exclude='pattern'`)
- Run in background (`background=true, notify_on_complete=true`) for large archives — 9router source alone can take 60+ seconds
- Verify with `file <archive>.zip` → should show "Zip archive data", not "gzip compressed data"
- Verify with `unzip -l <archive>.zip | tail -5` → shows file count and total size

## Excluding Cron (Operator Preference)

If the operator does not want cron jobs in the backup, omit `.hermes/cron/` from the file list. Cron jobs are tied to the current Hermes gateway instance and may not be portable.

## Sizing Reference (Aug 2026)

| Component | Size | Files |
|-----------|------|-------|
| Active skills | ~50 MB | 596 files, 77 SKILL.md |
| Cached skills | ~22 MB | ~600 files, 121 SKILL.md |
| Bot source code (excl. node_modules) | ~varies | depends on bot count |
| Memory + config | ~30 KB | 4 files |
| **Total archive** | **~56 MB** | **~12,560 files, 207 SKILL.md** |

## Verification

After creating the archive:

```bash
# File count
tar -tzf /root/W2E_Agent_<Month>.zip | wc -l

# Skill count
tar -tzf /root/W2E_Agent_<Month>.zip | grep "/SKILL\.md$" | wc -l

# Confirm key files present
tar -tzf /root/W2E_Agent_<Month>.zip | grep -E "(SOUL\.md|config\.yaml|MEMORY\.md|USER\.md)"
```

## Pitfalls

| Issue | Cause | Fix |
|-------|-------|-----|
| `tar` timeout on large directories (9router) | node_modules/.next bloat | Add `--exclude` for node_modules and .next, or run in background with `notify_on_complete=true` |
| `zip: command not found` | zip package not installed on VPS | `apt-get install -y zip` — do NOT fall back to `tar.gz`, operator needs Windows-compatible ZIP |
| `tar.gz` file cannot be opened on Windows PC | Used `tar` instead of `zip` | Always use `zip -r` with `-x` exclusion patterns. Verify with `file <archive>.zip` shows "Zip archive data" |
| Archive takes 60+ seconds (9router) | Large source tree even after exclusions | Run in background with `notify_on_complete=true`; foreground timeout (60s) is insufficient |
| Missing bot directories | Bot folder name doesn't match `*-bot` pattern | Use `pm2 jlist` to discover all `pm_cwd` paths |
| Duplicate skills in archive | Active skills dir + cache skills dir overlap | Acceptable — dedup happens on restore. Total SKILL.md count will be higher than unique skill count |
| Archive too large (>100MB) | Forgot to exclude node_modules or .next | Always include all exclusion flags; verify with `du -sh` on each bot dir before archiving |
| 9router backup exceeds timeout | `.next/standalone/` contains built server + static assets | Exclude `.next/` directory entirely; rebuild on restore via `npm run build` |
