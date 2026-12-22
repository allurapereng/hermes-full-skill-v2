# VPS Migration — Backup & Restore Drag-and-Drop

## VPS Migration — Backup & Restore Drag-and-Drop

Backup pattern untuk pindah VPS: backup skill + persona + config + tools doang (file-based), SKIP node_modules/cache/binary. Restore di VPS baru tarik ulang dependensi via script.

### Apa yang Bisa Dicopy Mentah (File-based)

| Item | Lokasi | Aman dicopy? |
|:-----|:-------|:------------:|
| `.hermes/` (skill, config, persona, memory) | `/root/.hermes/` | ✅ **LANGSUNG JALAN** |
| Bot scripts (TitanX, Joincare, dll) | `/root/*-bot*/` | ✅ **LANGSUNG JALAN** |
| NFT Sniper tool | `/root/nft-public-mint/` | ✅ **LANGSUNG JALAN** |
| Codegraph binary (static) | `/opt/codegraph/` | ✅ **Static binary — langsung jalan** |
| SOUL.md, AGENTS.md, dll | `/root/.hermes/` | ✅ **LANGSUNG JALAN** |
| .env + credentials | `/root/.hermes/.env` | ✅ **LANGSUNG JALAN** |

### Apa yang Harus Install Ulang di VPS Baru

| Item | Kenapa | Cara Install |
|:-----|:-------|:------------|
| `node_modules/` (camofox) | Native binding beda OS | `npm install camofox-browser` |
| Python packages (browser-use, vibe-trading) | Python version bisa beda | `pip install git+https://github.com/...` |
| Playwright chromium | Binary browser — beda OS | `python3 -m playwright install chromium` |
| Node.js + npm | Runtime | `curl -fsSL https://deb.nodesource.com/setup_22.x \| bash -` |
| PM2 | Process manager | `npm install -g pm2` |

### Backup ~/.hermes — Prosedur Teruji (staging rsync → zip → verifikasi)

Jangan `zip -r` langsung dari `~/.hermes` dengan daftar `-x` — gampang bocor runtime binary (chrome/libpython/node/ffmpeg) yang bikin zip 100MB+ dan tetep gak kepakai. Pakai staging rsync:

```bash
rm -rf /root/backup-hermes && mkdir -p /root/backup-hermes/hermes
rsync -a \
  --exclude='node' --exclude='bin' --exclude='lsp' --exclude='sessions' \
  --exclude='cache' --exclude='logs' --exclude='installs' --exclude='sandboxes' \
  --exclude='runtime' --exclude='audio_cache' --exclude='image_cache' \
  --exclude='hermes-agent' --exclude='pending' --exclude='pending_messages' \
  --exclude='backup' --exclude='backups' --exclude='shared' --exclude='pairing' \
  --exclude='hooks' --exclude='platforms' --exclude='source-checks' \
  --exclude='plugin-update-checks' --exclude='kanban' --exclude='kanban.db' \
  --exclude='kanban.db-shm' --exclude='kanban.db-wal' \
  --exclude='state.db' --exclude='state.db-wal' --exclude='state.db-shm' \
  --exclude='state/' \
  --exclude='.hub' --exclude='.curator_backups' --exclude='.archive' \
  --exclude='python-3*' --exclude='node-2*' --exclude='ffmpeg-*' \
  --exclude='chromium-*' --exclude='uv-*' --exclude='npm-*' \
  --exclude='ripgrep-*' --exclude='tirith-*' --exclude='fetch-*' \
  --exclude='agent-browser-*' \
  /root/.hermes/ /root/backup-hermes/hermes/

cd /root/backup-hermes && rm -f /root/<NAMA>.zip && zip -rq /root/<NAMA>.zip hermes
unzip -t /root/<NAMA>.zip 2>&1 | tail -3    # wajib "No errors detected"
unzip -l /root/<NAMA>.zip | tail -2         # jumlah entri + ukuran
rm -rf /root/backup-hermes                  # staging WAJIB dibersihin — operator benci folder sampah
```

**Checklist komponen wajib ada di zip** (cek via `unzip -l <zip> hermes/<path>`): `SOUL.md`, `config.yaml`, `prefill.json`, **`.env`**, `memories/MEMORY.md`, `memories/USER.md`, `skills-index.md`. Hitung skill: `unzip -l <zip> | grep -c SKILL.md`. Lapor: nama zip, ukuran, jumlah file, MD5.

### Restore di VPS Baru

```bash
# 1. Upload zip → VPS baru
# 2. Ekstrak (struktur zip: hermes/ di dalam)
unzip <NAMA>.zip -d /root/       # hasil /root/hermes/ → rename jadi /root/.hermes
# 3. Edit /root/.hermes/config.yaml SAJA: API key provider + token Telegram
# 4. Jalankan gateway — skill, persona, memory, tools udah otomatis kepasang
```

### Pitfalls
- **Jangan copy node_modules mentah** — native `.node` file error kalo OS/arch beda. Selalu `npm install` ulang.
- **Codegraph binary STATIC** — aman dicopy lintas VPS (gak perlu install ulang).
- **Jangan backup sessions/ atau logs/** — isinya data sementara, gak berguna di VPS baru.
- **UV cache tiba-tiba 2.7GB+** — bersihin SETELAH install Python besar.
- **Docker compose Dify butuh 5GB+** — minimal VPS 25GB. Pake source code aja kalo VPS kecil.

