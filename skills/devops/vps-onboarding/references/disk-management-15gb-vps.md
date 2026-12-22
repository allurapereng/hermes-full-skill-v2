# Disk Management — VPS 15GB

## Berapa Banyak Tool yang Muat?

Dari pengalaman real install di VPS 15GB (verifikasi September 2026):

| Tool | Size | Wajib? |
|:-----|:----:|:------:|
| Hermes Agent | ~500MB | ✅ Wajib |
| 9router (Next.js) | ~1.5GB | ✅ Wajib |
| Codegraph binary | ~282MB | ✅ Recommended |
| Camofox-browser (node_modules) | ~84MB | ✅ Kalo perlu stealth |
| Browser-use + Playwright chromium | ~200MB | ✅ Kalo perlu auto-browser |
| Vibe-Trading | <5MB | ✅ Ringan |
| npm cache | ~100MB | Bisa dihapus |
| pip/uv cache | ~2.7GB 🔴 | **WAJIB DIHAPUS** kalo habis install |
| Camofox browser cache (~/.cache/camoufox) | ~1.3GB | Bisa dihapus (muncul tiap run) |
| Docker Dify (30+ images) | ~5GB+ | ❌ **GAK MUAT di 15GB** |
| Docker postgres:15-alpine + redis:6-alpine | ~458MB | ⚠️ Cukup buat middleware aja |
| Dify source code (clone doang) | ~500MB | ✅ Alternatif lebih ringan |
| PM2 logs | ~50MB | Bisa dirotate |

## Urutan Bersihin (dari yang paling berdampak)

```bash
# 1. UV/PIP cache — INI PALING GEDE (2.7GB kalo abis install besar)
rm -rf /root/.cache/uv/*
rm -rf /root/.cache/pip

# 2. Camoufox cache (1.3GB — muncul tiap run, aman dihapus)
rm -rf /root/.cache/camoufox

# 3. Docker images gak dipake
docker system prune -af --volumes
docker rmi ubuntu/squid  # 303MB — image proxy, hapus kalo gak pake

# 4. Dify source code — kalo belum kepake
rm -rf /opt/dify

# 5. .next build cache (719MB — bisa dibuild ulang)
rm -rf /root/9router/.next

# 6. npm cache
rm -rf /root/.npm/_cacache
rm -rf /root/node_modules/.cache

# 7. Log sistem + journal
journalctl --vacuum-time=2d
rm -f /var/log/*.gz /var/log/*.old /var/log/*.log.* 2>/dev/null
apt-get clean

# 8. Playwright browser (bisa diinstall ulang)
rm -rf /root/.cache/ms-playwright

# 9. Temp files
rm -rf /tmp/*
```

## Contoh Bersihan Real (September 2026)

Dari VPS 15GB setelah upgrade 9 repo sekaligus:

| Item | Ukuran | Dihapus? |
|:-----|:------:|:---------|
| UV cache | 2.7GB | ✅ Hapus |
| Dify source | ~500MB | ✅ Hapus |
| Docker images (postgres + redis) | 458MB | ✅ Prune |
| APT cache | ~100MB | ✅ Hapus |
| Log lama | ~20MB | ✅ Hapus |
| /tmp/ | ~220KB | ✅ Hapus |
| **Total recovered** | **~3.8GB** | ✅ |
| **Disk before** | 100% (125MB free) | ❌ |
| **Disk after** | 77% (3.4GB free) | ✅ |

## Aturan Emas

1. `df -h /` SEBELUM install apapun yang gede.
2. Kalo install Dify pake source code, bukan Docker (500MB vs 5GB+).
3. Kalo disk < 3GB, jangan install tool baru — bersihin dulu.
4. Docker compose resmi Dify = 30+ image = ~5GB. **Minimal VPS 25GB**.
5. UV cache adalah silent space killer — bersihin SETELAH setiap install Python besar.
6. RM .next cache aman — tinggal `npm run build` lagi (tapi butuh ~2GB build sementara).
7. Banyak library npm di-`npm install` lebih ringan daripada di-copy zip (native binding beda OS).
8. Codegraph binary static — aman dicopy ke VPS lain (gak perlu install ulang).