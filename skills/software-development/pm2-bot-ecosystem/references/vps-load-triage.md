# Triage kesehatan VPS & beban (perintah "cek beban")

Dipakai saat operator bertanya beban/kesehatan VPS, atau sebelum menambah mesin baru ke box yang sudah penuh proses.

## 1. Kumpulkan metrik dalam satu batch

```bash
date; uptime; nproc; grep -m1 'model name' /proc/cpuinfo; free -h; df -h / | tail -1
ps -e | wc -l                                             # total proses
ps -eo stat,comm | awk '$1 ~ /Z/' | wc -l                 # zombie
ss -s                                                     # total / estab / timewait
vmstat 1 2 | tail -2                                      # IO idle / blok
pm2 jlist | python3 -c "import sys,json,collections as C;d=json.load(sys.stdin);print(len(d),C.Counter(x['pm2_env']['status'] for x in d))"
ps -eo rss,comm --no-headers | awk '{a[$2]+=$1} END{for(k in a) if(a[k]>50000) printf "%-16s %5.0f MB\n",k,a[k]/1024}' | sort -k2 -rn | head
ps -eo pcpu,pmem,etime,comm --sort=-pcpu | head -12
du -sh /root/.pm2/logs/* | sort -rh | head -5
pm2 list | grep -E "errored|online" | wc -l
```

Selalu pakai `comm` (atau `ps -eo args | cut -c1-90`): baris peluncur Hermes/gateway bisa beberapa KB dan
menenggelamkan keluaran yang justru dibutuhkan.

## 2. Angka yang dilaporkan (baseline box 8 vCPU / 15 Gi / 436 G)

- Load: `load1/load5/load15` + **rasio terhadap `nproc`** (0.06/8 ≈ 0,8%).
- RAM: pakai `available` (bukan `free`); sebut `buff/cache` dan **swap 0** (tanpa bantalan OOM).
- Disk: `df -h /` persen terpakai + sisa. Di atas ~85% mulai cari pembersihan.
- Proses: total · zombie (harus 0) · koneksi `ss -s` (estab menumpuk = mesin menyapu terlalu banyak host serempak).
- PM2: `total / online / stopped / errored` + daftar mesin yang benar-benar bekerja (baris log putaran baru).
- RAM per grup proses (grup `comm`): hermes/gateway · python · camoufox · node — menunjuk siapa yang menahan memori.

## 3. Tangga gejala → penyebab

| gejala | periksa dulu | tindakan |
|---|---|---|
| load tinggi, RAM lega | `ps -eo pcpu,comm --sort=-pcpu` | turunkan jumlah worker / perbesar jeda mesin penyebab |
| load rendah tapi hasil 0 | state putaran mesin + ukuran antrean | antrean habis / pemilih kerja mengulang → arahkan ke antrean baru atau hentikan |
| RAM `available` tipis | RSS terbesar (camoufox/firefox, browser) | kurangi worker browser serempak; catat bahwa tanpa swap lonjakan = OOM |
| disk sesak | `du -sh /root/* | sort -rh` | buang cache/installer/`__pycache__`; JANGAN hapus `/root/download`, `/root/download-local`, `.git` kloning audit |
| zombie > 0 | `ps -o ppid= -p <zombie>` | restart proses INDUK per-PID (dilarang `pkill`/`pgrep -f` di VPS bersama) |
| `errored` di PM2 | `pm2 logs <nama> --lines 20` | kalau port/layanan sudah diambil alih proses lain, tulis penggantinya; jangan hidupkan buta (bentrok port) |
| `estab` ratusan | proses penyapu + jeda | pastikan batas laju GLOBAL (mis. 5 req/detik) benar-benar dipakai |
| log PM2 membengkak | `du -sh /root/.pm2/logs/*` | `pm2 flush <app>` / rotasi; log raksasa memperlambat pembacaan bukti |

## 4. Setelah menambal kode yang dipegang daemon

1. `python3 -m py_compile` bersih + uji instansiasi (impor, panggil `__init__`) — bukan hanya "compile OK".
2. `grep -c "<frasa galat>" /root/.pm2/logs/<nama>-out.log` sebagai garis dasar.
3. Cari baris `jeda <N>s` di ekor log (saring `grep -vE "LeakWarning|_enter"`), restart di jendela tidur itu.
4. Sesudah: penghitung galat **tidak bertambah** + ada baris log putaran baru. Itu buktinya; status `online` bukan.

## 5. Bentuk laporan yang diminta operator

- Satu angka per metrik, berlabel, tanpa tabel lebar; verdict di kalimat pertama, bukan setelah daftar.
- Selalu sertakan blok versi/keadaan mesin di ekor jawaban bila aksi ini mengubah sistem (restart/tambalan).
- Sebut jujur apa yang **tidak** diperiksa (mis. port tidak dipetakan, kelas tak teruji) — satu baris, tanpa basa-basi.
