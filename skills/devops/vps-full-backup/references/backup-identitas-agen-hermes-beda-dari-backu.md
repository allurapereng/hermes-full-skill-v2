# Backup identitas agen (`~/.hermes`) — beda dari backup bot

## Backup identitas agen (`~/.hermes`) — beda dari backup bot

Yang MASUK: `SOUL.md`, `IDENTITY.md`, `AGENTS.md`, `config.yaml`, `prefill.json`, `skills/`,
`memories/`, `memory/`, `tools/` (skrip custom saja), `audit*`/laporan, `flash-arb/`, `hermes-bridge/`,
`cron/`, `hooks/`, `plugins/`, `platforms/`, `kanban.db`, `vault/`, `auth.json`, `state.db`.

Yang BUANG: `tools/{python-*,node-*,ffmpeg-*,chromium-*,uv-*,npm-*,*-linux-x64}` (~1,6G),
`installs/` (751M), `hermes-agent/` (922M sumber), `cache/`, `logs/`, `sessions/`, `audio_cache/`,
`image_cache/`, `sandboxes/`, `runtime/`, `*.db-shm`/`*.db-wal`, `*.lock`/`*.sock`.

Tujuan nyatanya: pindah VPS = extract + edit `config.yaml` (API key provider + token Telegram) → gateway jalan.

### Resep terbukti: staging hardlink → prune → zip

```bash
STG=/root/_stage; rm -rf "$STG"; mkdir -p "$STG"
cp -al /root/.hermes "$STG/hermes"        # hardlink: instan, nol byte tersalin
cd "$STG/hermes"
rm -rf cache installs logs sessions sandboxes runtime telemetry hermes-agent bin lsp node pending
rm -f  state.db state.db-wal state.db-shm
rm -rf tools/*-linux-x64 tools/chromium-*
find . -type d \( -name __pycache__ -o -name node_modules -o -name .venv \) -prune -exec rm -rf {} + 2>/dev/null
cd "$STG"
zip -r -6 -y /root/<nama-yang-diminta-operator>.zip hermes README-RESTORE.md MANIFEST-<nama>.txt
```

**Kenapa hardlink clone (`cp -al`)**: struktur folder baru dengan file menunjuk inode yang sama, jadi prune di klon sama sekali tidak menyentuh `~/.hermes` asli dan tidak ada byte yang disalin — backup identitas jadi kerjaan detik-an, bukan tunggu copy gigabyte.

**Prefix `hermes/` di dalam zip (bukan `.hermes/`)**: extract langsung memberi folder yang kelihatan; folder bertitik sering tak terlihat di Windows. Operator tinggal rename jadi `~/.hermes`.

Zip identitas agen ini kecil (±20-25 MB walau berisi 300+ SKILL.md + seluruh memori), jadi **boleh dikirim langsung ke chat Telegram** (limit 50 MB per file) — berbeda dari backup VPS penuh yang harus lewat `scp`/`split`.

**README-RESTORE.md di akar zip wajib memuat 5 langkah**: (1) extract → folder `hermes/`, (2) jadikan `~/.hermes` (rename yang lama dulu kalau ada), (3) isi ulang API key provider + token Telegram di `config.yaml`, (4) `hermes gateway run`, (5) `hermes config check` exit 0 + tes kirim 1 pesan. Sebutkan juga bahwa `auth.json`/`vault/` ikut terbawa → jangan dibagikan.

Jadikan resep ini **script permanen** di `/root/<nama>.sh` supaya operator bisa mengulang sendiri kapan pun; lapor path script + sha256 zip tiap kali dijalankan.

