# Data Recovery: registered.json from Rocky Bot

## Scenario
User lost `registered.json` (1.45 MB, ~1001 accounts) from Recycle Bin on Drive E (Windows). File was overwritten by game installation. Recuva recovered a 1.5 MB file but it was entirely zero-filled (null bytes).

## Recovery Attempts (Aug 2026)

### Sources Scanned
1. **VPS filesystem** — `/root/rocky-bot/` deleted, no trace in any backup ZIP
2. **Session history** — Hermes chat logs captured Rocky bot output: only 1 account registered (markwu), not 1001
3. **PM2 logs** — rocky-register was one-shot, registered 1 account, exited clean
4. **Disk carving** — `/dev/sda1` scanned 1.95 GB, zero Rocky JSON fragments found
5. **Uploaded corrupted file** — 1.5 MB of pure null bytes, zero JSON recoverable

### Key Finding
The 1001-account `registered.json` was likely generated on the user's Windows PC, not on this VPS. The VPS only ever ran Rocky bot as a one-shot registration script that produced 1 account.

### Recovery Path (for future reference)
For disk recovery on Windows:
1. `ddrescue` → create raw sector image of the drive to a different physical disk
2. `bulk_extractor` → scan for JSON strings matching patterns
3. `PhotoRec` / `TestDisk` → file carving
4. Custom Python script scanning for: `"status":"registered"`, `"rockywallet"`, `"partyId"`, `"walletId"`

### Patterns to Search For
```
"status"\s*:\s*"registered"
"username"\s*:\s*"
"rockywallet-
"partyId"\s*:\s*"rockywallet
"email"\s*:\s*"
"walletId"\s*:\s*"
```

### Critical: Preserve the Drive
- Do NOT write ANYTHING to the drive being recovered
- Create image FIRST, then scan the image
- Every write to the source drive risks overwriting more fragments

## Log File Parsing Recovery (SUCCESSFUL — Aug 2026)

### Discovery
User uploaded PM2 `out.log` files from the Rocky bot. These logs contained the full registration output for each account, including:
- `Username: <name>`
- `Email: <email>`
- `Party ID: rockywallet-<username>::<fingerprint>`
- `Wallet ID: <uuid>`
- `✅ REGISTRATION COMPLETE!`

### Extraction Method
Parse log files line-by-line, extract fields via regex, reconstruct JSON objects:

```python
import re, json

patterns = {
    'username': r'Username:\s*(\S+)',
    'email': r'Email:\s*([\w.+-]+@[\w.-]+\.\w+)',
    'partyId': r'Party ID:\s*(\S+)',
    'walletId': r'Wallet ID:\s*([\w-]+)',
}

# Walk lines, build account objects
# Deduplicate by email
# Save as JSON array
```

### Results
- `out.log` (5.4 MB, 71638 lines) → 112 accounts
- `out__2026-07-31_00-00-00.log` (8.9 MB, 91206 lines) → 310 accounts
- Combined unique: 422 accounts (deduplicated by email)

### Limitation
Log files contain `username`, `email`, `partyId`, `walletId` but NOT:
- `mnemonic` (generated random, never logged)
- `privateKey` (derived from mnemonic, never logged)
- `password` (fixed: `Oreo0909@` — known from source code)
- `access_token` (from API response, not logged)

### Partial Recovery via Reference File
User uploaded a smaller `registered.json` (242 accounts, 368 KB) that was still intact. This file had full data including mnemonic and privateKey. Merging:
- 242 accounts from intact reference file (FULL data)
- 422 accounts from log parsing (PARTIAL data — no mnemonic/privateKey)
- Total unique: 664 accounts

### Lesson
**PM2 `out.log` files are a recovery source for lost data.** They contain the stdout of bot runs, which often includes structured output (registration results, claim confirmations, balance checks). When the primary data file is lost:
1. Check PM2 logs: `/root/.pm2/logs/` and `<bot-folder>/pm2-out.log`
2. Check Hermes session history: `session_search(query="keyword")`
3. Check Hermes cache: `/root/.hermes/cache/documents/`
4. Check any uploaded files in the chat
5. Parse with regex to reconstruct JSON objects