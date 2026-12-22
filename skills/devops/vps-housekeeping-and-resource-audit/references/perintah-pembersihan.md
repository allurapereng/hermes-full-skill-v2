# Perintah pembersihan & diagnosa (siap jalankan)

Semua perintah dirancang aman: tidak menyentuh `~/.hermes`, tidak menyentuh folder proyek operator, dan selalu bisa
"diukur" sebelum/sesudah. Jalankan per langkah, lalu catat angkanya.

## 1. Inventaris

```bash
df -h / | tail -1
du -sh /root/* 2>/dev/null | sort -hr | head -15
for d in /root/.cache /root/.npm /var/cache/apt /var/log/journal /tmp; do
  [ -e "$d" ] && printf "  %-24s %s\n" "$d" "$(du -sh "$d" 2>/dev/null | cut -f1)"
done
journalctl --disk-usage
ps -eo pid,etimes,%cpu,%mem,rss,args --sort=-rss | head -15
```

## 2. Cache paket & journal

```bash
S0=$(df -m / | tail -1 | awk '{print $3}')
rm -rf /root/.cache/pip
npm cache clean --force
apt-get clean && rm -rf /var/cache/apt/archives/*.deb
journalctl --vacuum-size=200M
S1=$(df -m / | tail -1 | awk '{print $3}'); echo "hemat $(( (S1-S0)/1024 )) GB"
```

## 3. `__pycache__` per folder proyek (JANGAN selebar /root)

```bash
TOT=0
for d in /root/<proyek1> /root/<proyek2> /root/<proyek3>; do
  [ -d "$d" ] || continue
  K=$(find "$d" -name "__pycache__" -type d -not -path "*/node_modules/*" 2>/dev/null | wc -l)
  find "$d" -name "__pycache__" -type d -not -path "*/node_modules/*" -prune -exec rm -rf {} + 2>/dev/null
  TOT=$((TOT+K))
done
echo "$TOT direktori __pycache__ dibuang"
```

> `find /root … -exec rm -rf` ditolak keras karena runtime Hermes ada di bawah `/root/.hermes/tools/`. Sebut alasan
> ini ke operator bila dia bertanya kenapa tidak sekali sapu.

## 4. Log PM2 & /tmp lama

```bash
pm2 flush
find /tmp -maxdepth 1 -mindepth 1 -mtime +2 -not -name "chrome-*" -exec rm -rf {} + 2>/dev/null
du -sm /tmp | cut -f1
```

## 5. Triage profil browser

```bash
cd /root/.camofox/profiles
# a) siapa yang menyimpan sesi platform bernilai
for p in */; do
  f="$p/cookies.sqlite"; [ -f "$f" ] || continue
  h=$(grep -ao "intigriti\|hackerone\|whitebit\|bugcrowd\|tickets\.kz" "$f" 2>/dev/null | sort -u | tr '\n' ',')
  [ -n "$h" ] && printf "  %-14s %s\n" "${p%/}" "$h"
done
# b) bersihkan cache di profil yang DISIMPAN (login tetap hidup)
for p in <profil-disimpan>; do
  rm -rf "$p"/{cache2,startupCache,shader-cache,safebrowsing,crashes,minidumps,storage/temporary} 2>/dev/null
  find "$p/storage/default" -maxdepth 2 -type d -name cache -prune -exec rm -rf {} + 2>/dev/null
done
# c) hapus profil sisa (tanpa sesi bernilai)
for p in <profil-sisa>; do [ -d "$p" ] && { echo "hapus $p $(du -sh "$p" | cut -f1)"; rm -rf "$p"; }; done
du -sh /root/.camofox
```

## 6. Diagnosa RAM/CPU (bahan laporan)

```bash
free -h
grep -E "MemTotal|MemFree|MemAvailable|Buffers|^Cached|SReclaimable|SwapTotal" /proc/meminfo
nproc; uptime; vmstat 1 3 | tail -3
ps -eo pid,%mem,rss,args --sort=-rss | head -12
ps -eo pid,etimes,%cpu,%mem,args --sort=-%cpu | head -12
ps -eo pid,etimes,%cpu,args --sort=-etimes | awk 'NR>1 && $2>172800 && $3<0.5 {print}'   # sisa menganggur >2 hari
```

## 7. Format ringkasan ke operator (contoh bentuk, isi dari hasil nyata)

```
disk : 148 GB → 130 GB terpakai (bebas 307 GB)
RAM  : total 15 GiB · program 4,2 GiB · buff/cache 8,4 GiB · tersedia 11 GiB · swap 0
CPU  : 8 core · load 0,54 · us 1–2% · id 97–99% · teratas: <proses> x%
kandidat menunggu keputusan: <folder> <ukuran> — <bisa/tidak bisa dibuat ulang, caranya>
laporan: /root/PEMBERSIHAN-<tanggal>.md
```

Jangan pernah menutup laporan dengan "sudah bersih" tanpa angka; operator memeriksa ulang angkanya sendiri.

## 8. Proses PM2 yang masih memegang data → lepas dulu, baru hapus

```bash
export HOME=/root
# a) cari pemakai: data dir sering hanya muncul di args, bukan di exec path
pm2 jlist | python3 -c "
import json,sys
for p in json.load(sys.stdin):
    sc=' '.join(str(p['pm2_env'].get(k) or '') for k in ('pm_exec_path','args','pm_exec_interpreter'))
    if '<slanga>' in sc.lower(): print(p['name'], p['pm2_env']['status'], sc[:100])"
ps -eo pid,etimes,args | grep -i "[<]pola-folder" | head -5
S0=$(df -m / | tail -1 | awk '{print $3}')
pm2 stop <nama> && pm2 delete <nama>      # + proses terkait yang sudah mati
sleep 3; ps -eo pid,args | grep -E "[<]pola-folder|[<]pola-proses" || echo "  tidak ada pemakai"
rm -rf /root/<folder-besar>
S1=$(df -m / | tail -1 | awk '{print $3}'); echo "hemat $(( (S0-S1)/1024 )) GB"
pm2 save                                   # keadaan stopped/terhapus ikut tersimpan
pm2 jlist | grep -c online                 # pastikan proses LAIN tetap hidup
```

## 9. Batas journald (turunkan RAM tanpa mematikan apa pun)

```bash
mkdir -p /etc/systemd/journald.conf.d
printf '[Journal]\nSystemMaxUse=64M\nSystemMaxFileSize=16M\nRuntimeMaxUse=32M\n' \
  > /etc/systemd/journald.conf.d/hermes-batas.conf
systemctl daemon-reload && systemctl restart systemd-journald
journalctl --disk-usage
ps -o pid,rss -C systemd-journald | tail -1        # RSS 295 MB → ~15 MB
```

> `journalctl --vacuum-size=` bisa melaporkan "freed 0B" (journal aktif di `/run`); batas konfigurasi di atas yang
> benar-benar menurunkan pemakaian tetap.

## 10. Kelompokkan pemakai RAM per aplikasi

```bash
python3 <skill>/scripts/diagnosa_ram.py     # RSS per kelompok + contoh proses terbesar
```

Pakai keluarannya untuk tabel laporan (kelompok · MB · jumlah proses), lalu tambahkan baris opsi yang BELUM dijalankan
beserta harganya (mis. "chromium bot 952 MB — hilang bila bot di-restart") supaya operator bisa memutuskan sendiri.
