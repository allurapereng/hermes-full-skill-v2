# Interpreter & dependensi: daemon mati karena venv, bukan karena kode
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Interpreter & dependensi: daemon mati karena venv, bukan karena kode


Gejala: entri PM2 `stopped`/`errored` dengan `ModuleNotFoundError: No module named '<paket>'` padahal paket itu ADA
(proyek punya `.venv` sendiri). Sebabnya entri dijalankan dengan interpreter default (`python` dari PATH), bukan venv
proyek. Buktikan dulu, jangan menebak:

```bash
ls -l <proyek>/.venv/bin/python*
<proyek>/.venv/bin/python -c "import <paket>; print('<paket>', <paket>.__version__)"   # ada di venv?
pm2 describe <nama> | grep -E "script path|interpreter|exec cwd"                     # catat cara start-nya
pm2 delete <nama>
pm2 start <proyek>/<entry>.py --name <nama> --interpreter <proyek>/.venv/bin/python --cwd <proyek>
pm2 save
```

Bukti sehat = **baris log baru ber-timestamp** dari proses itu, bukan status `online` (status tetap `online`
walau prosesnya crash-loop di detik yang sama). Kalau entri lahir dari `ecosystem.config.js`, tulis `interpreter`
dan `cwd` di berkas itu — kalau tidak, `pm2 resurrect` mengembalikannya ke interpreter default dan bug yang sama
muncul lagi setelah reboot.

### `pm2` tidak ada di PATH shell non-login

Skrip PM2/loop yang dijalankan shell non-login bisa gagal `pm2: not found` (symlink `/usr/local/bin/pm2` menunjuk node
yang tidak ada di PATH). Jangan menyimpulkan daemonnya hilang — panggil biner aslinya:
`/root/.hermes/tools/node-*/bin/pm2 <subperintah>` (atau `bash -lc 'pm2 …'`). Sebaliknya, saat skrip dijalankan dari
shell interaktif operator, `pm2` biasa sudah benar; jangan menuliskan path absolut ke skrip yang juga dijalankan manusia.

### Restart tanpa CLI `pm2`: bunuh PID-nya, PM2 yang menyalakan ulang

Kalau perintah `pm2` ditolak sebelum jalan (pembungkus/lifecycle menolak biner itu, atau `pm2: not found`), jangan
menyimpulkan daemonnya tak bisa diatur. Hampir semua entri dipasang `autorestart=true`: **menghentikan prosesnya
saja sudah cukup**, PM2 menyalakannya kembali.

```bash
PID=$(ps -eo pid,args | awk '/node .*<penanda khas>/ && !/awk/ {print $1; exit}')
kill "$PID"; sleep 6
ps -eo pid,etime,args | awk '/node .*<penanda khas>/ && !/awk/ {print "PID baru:", $1, "umur", $2}'
```

- Penandanya harus **khas skrip/proyek itu** (nama berkas entry, potongan cwd) — jangan `node`/`python` polos, di VPS
  bersama itu membunuh pekerjaan tetangga. Bot Telegram yang sedang long-poll pulih dalam ~6 detik.
- **Bukti restart = PID baru dengan `etime` muda**, bukan status PM2. Kalau 10 detik kemudian tidak ada PID baru, entri
  itu memang tanpa autorestart → baru pakai jalur `pm2` (path absolut) atau jadikan pembungkus loop.
- Berlaku juga setelah mengubah berkas DATA panel (`data/*.json`): proses memuat isinya saat start, jadi berkas benar
  tapi layar masih lama sampai di-restart. Buktikan isi berkasnya lewat pustaka panel itu sendiri
  (`node -e "const p=require('./lib/providers'); console.log(Object.keys(p.daftar()))"`), bukan lewat tampilan.

### Endpoint ber-kredensial di jalur URL

RPC QuickNode (dan penyedia sejenis) menaruh token di **jalur URL**, bukan header. Probe tanpa token membalas
`000`/`401` dan itu **BUKAN bukti layanan mati**. Sebelum menyatakan sebuah hulu mati — apalagi melaporkannya ke
operator yang akan memutuskan ganti penyedia — uji URL LENGKAP yang dipakai proses (baca dari `.env` proyek), lalu
kirim koreksi terbuka bila laporan sebelumnya salah. Hulu mati yang sesungguhnya cukup dikenali dari proxy: hulu
dilewati otomatis dan `terbaik` jatuh ke hulu publik.

**Ganti penyedia = tambal KODE pemanggil, bukan cuma setelan.** Tiap penyedia menaruh kunci di tempat berbeda
(QuickNode: jalur URL · Tatum: header `x-api-key`). Bot yang selama ini hanya `requests.post(url, json=...)`
membalas `401` untuk **SEMUA** metode begitu URL diganti — saldo terbaca 0, blockhash gagal, transaksi tidak pernah
terkirim — padahal URL-nya benar dan `curl` dengan header berhasil. Pola perbaikan: satu helper header per-host
(`_kepala_rpc(url)` → bila host `tatum.io`, ambil kunci dari setelan lalu jatuh ke berkas 0600, kembalikan
`{"x-api-key": k}`) yang dipakai **semua** jalur panggilan — baca saldo dan kirim transaksi biasanya ada di modul
berbeda (`dompet.py` vs `eksekusi.py`), jadi tambal keduanya. Uji lewat modul bot dengan venv-nya sendiri
(`<proyek>/.venv/bin/python -c "from app import eksekusi; print(eksekusi._call('getSlot',[]))"`) — `curl` yang
berhasil tidak membuktikan botnya bisa. Isi setelan `rpc_tambahan` dengan RPC publik sebagai cadangan: penyedia
berbayar bisa lebih lambat daripada hulu sebelumnya (mis. 250 ms vs 50 ms) dan kuotanya bisa habis.

