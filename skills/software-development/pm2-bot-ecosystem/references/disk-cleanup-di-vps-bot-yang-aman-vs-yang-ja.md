# Disk cleanup di VPS bot — yang aman vs yang jangan disentuh

## Disk cleanup di VPS bot — yang aman vs yang jangan disentuh

Urutan pengecekan (bukan langsung hapus): `df -h /` → `du -sh /root/* | sort -rh` →
`du -sh /usr /var /snap /tmp` → baru target spesifik.

AMAN dibersihkan (tidak mengganggu proses yang jalan):

| Target | Perintah | Catatan |
|---|---|---|
| PM2 logs | `pm2 flush` | Aman saat bot online; log interlink bisa 36 MB |
| **Truncate log file besar (alternatif pm2 flush)** | `> /path/to/big.log` | Kalau mau target spesifik tanpa `pm2 flush`, truncate langsung: `> /root/rialo-bot/logs/sentinel-out.log`. File handle tetap valid, proses tidak restart. Verified: 179MB sentinel-out.log dikosongkan tanpa restart. |
| Playwright browser binaries | `rm -rf ~/.cache/ms-playwright` | **~1.3 GB** — Chromium binary dari Playwright. Cek dulu proses aktif: `ps aux | grep -i playwright`. |
| Camoufox browser data | `rm -rf ~/.cache/camoufox` | **~1.3 GB** — Browser profile Camoufox. Cek proses aktif dulu: `ps aux | grep -i camoufox`. |
| WebDriver Manager | `rm -rf ~/.wdm` | ~35 MB — WebDriver binary cache (ChromeDriver, dll). |
| system journal (vacuum-by-time) | `journalctl --rotate; journalctl --vacuum-time=3d` | ~184 MB → ~25 MB. Lebih aman daripada vacuum-size. |
| apt cache | `apt-get clean` | ~135 MB |
| pip cache | `rm -rf ~/.cache/pip` | ~78 MB |
| npm cache | `npm cache clean --force` | ~13 MB (tapi `/root/.npm/` bisa 876MB — hapus folder langsung: `rm -rf /root/.npm/`) |
| `__pycache__` | `find /root -type d -name __pycache__ -exec rm -rf {} +` | Ratusan direktori, aman. |
| fontconfig cache | `rm -rf ~/.cache/fontconfig /var/cache/fontconfig` | ~6 MB, regenerasi otomatis. |
| mesa shader cache | `rm -rf ~/.cache/mesa_shader_cache` | ~1.3 MB. |
| Hermes log rotasi | `rm ~/.hermes/logs/*.log.[0-9]*` | JANGAN hapus `agent.log` aktif. |
| scratch `/tmp` | hapus subfolder riset yang sudah tidak dipakai | Cek dulu `du -sh /tmp/*`. |

**Urutan penanganan ketika disk > 80% (verified: 87% → 62%, 3.2GB freed):**
1. Truncate log besar (instan, 100-200MB)
2. Playwright + Camoufox cache (total ~2.6 GB)
3. Journal vacuum (~150 MB)
4. APT + pip cache (~200 MB)
5. Sisanya (WDM, fontconfig, dll ~50 MB)

JANGAN disentuh: `node_modules` bot yang jalan, `.venv`, `.next/standalone` (app aktif), `~/.hermes/sessions`, file data akun, `~/.pm2/`.

JANGAN disentuh: `node_modules` bot yang jalan, `.venv` (Camoufox ~1,3 GB di
`~/.cache/camoufox` — dibutuhkan bot yang solve Turnstile), `/root/9router/.next/standalone`
(app aktif), `~/.hermes/sessions` (riwayat sesi), file data akun.

Setelah cleanup WAJIB verifikasi proses tidak terganggu:

```bash
pm2 list | grep -cE "online"          # jumlah harus sama seperti sebelum cleanup
pm2 list | grep -E "stopped|errored"  # harus kosong
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:20127/v1/models
# 401 = SEHAT (endpoint hidup, hanya butuh API key). 000/timeout = mati.
```

⚠️ `curl` balas **401 bukan berarti rusak** — untuk gateway yang gated API key, 401 justru
bukti proses hidup dan merespons. Yang menandakan mati: `000`, connection refused, timeout.

### Jangan salah baca "68%" sebagai RAM

Operator pernah bertanya "memory gue kepakai 68% itu kenapa?" — angka 68% yang dia lihat di
footer `pm2 list` (`disk: ... / 67.99%`) itu **DISK**, bukan RAM. Cek dua-duanya dan sebut
mana yang mana:

```bash
df -h /        # disk
free -h        # RAM (baris \"available\" yang relevan, bukan \"used\")
```

Kasus nyata: disk 68% (mepet) tapi RAM justru sehat — 1,2 GB dipakai, 2,3 GB available dari
3,8 GB. Kalau langsung mengasumsikan RAM, diagnosis dan tindakannya salah arah.

### Backup data akun lintas-bot sebelum/sesudah cleanup

Operator meminta ZIP untuk disimpan di PC lokal. Pola yang dipakai (`/root/backup-akun.sh`):
`rsync -a` per folder bot dengan `--exclude` untuk `node_modules/`, `.venv/`, `venv/`,
`__pycache__/`, `.git/`, `browser-profiles/`, `*.log`, `logs/`, `.next/`, `dist/`, `build/`
→ ukuran turun dari ratusan MB jadi ~1,6 MB untuk 11 bot, kode + data + config tetap utuh.

Wajib: format **`zip -r`** (bukan `tar.gz` — operator memakai Windows), `rm -f` file lama
dulu karena `zip` menambahkan ke arsip yang ada, sertakan snapshot `pm2 list` +
`~/.pm2/dump.pm2` + `MANIFEST.md` di folder `_catatan/`, lalu **verifikasi**:

```bash
unzip -t <file>.zip | tail -2                       # \"No errors detected\"
unzip -l <file>.zip | grep -iE 'registered|accounts|secret-|session-|wallets'
chmod 600 <file>.zip
```

Jangan lapor \"backup selesai\" tanpa grep file kritis — ZIP bisa sukses tapi kosong dari
data akun kalau pola `--exclude` terlalu agresif.

