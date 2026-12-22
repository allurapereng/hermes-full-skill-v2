# Saklar pusat /setingan & filter hemat token (ekosistem panel 8080)

## Arsitektur saklar
- Sumber kebenaran: `/root/solscan/data/kendali.json`. Kunci: `induk`, `solana`, `robinhood`, `tele`, `sumber{pumpfun,stonkfun,pons}`, `panel{analisa,belijual,bonding,dexpaid,fomo}`.
- Pembaca: `/root/kendali_cek.py` — stdlib-only, cache ±2 dtk, dipakai venv mana pun lewat `sys.path.insert(0, "/root")`. API: `induk_hidup()`, `panel_hidup(nama)`.
- Hierarki: INDUK paling atas — induk mati = semua panel mati walau saklar panel nyala. `panel_hidup(n)` = `induk_hidup() and panel[n]`.
- `kendali.py::simpan()` wajib menulis kunci `panel` eksplisit — kunci yang tak ditulis hilang tiap kali berkas ditulis ulang.
- `set_induk(True)` memulihkan kunci lama dari snapshot internal (`tele`, dsb.): setelah menyalakan induk, paksa ulang kunci yang harus tetap mati.
- Panel ber-loop (analisa/belijual/bonding/fomo) beri gerbang DI LOOP; panel on-demand (dexpaid/cari/wallet) beri gerbang DI HANDLER — tanpa itu panel tetap menjawab saat saklarnya mati.

## Checklist menambah saklar panel baru (6 titik)
1. `solscan/app/kendali.py`: tambah nama di `BAWAAN["panel"]` DAN tuple `PANEL`.
2. `/root/kendali_cek.py`: tambah nama di tuple `PANEL` (berkas terpisah — gampang kelewat).
3. `solscan/web/panel.py`: tambah nama di whitelist POST `/api/setingan`.
4. `solscan/web/setingan.html`: baris kartu (id `sak<Nama>`, `onclick balikSak('panel','<nama>')`) + baca `pa.<nama>` di `tampil()`.
5. Panel target: pasang gerbang (loop atau handler, lihat di atas) → saat mati sajikan cache/jawab kosong, JANGAN panggil API eksternal.
6. Tulis keadaan ke `kendali.json` (tulis-sementara + `os.replace`), restart panel + `anazmedia`, verifikasi: GET `/api/setingan` memuat kunci, id kartu ada di HTML, panel menjawab "saklar mati" saat dimatikan.

## Filter hemat token (panggilan harga/kuota dibayar per koin)
- Buang koin di SQL/langkah awal SEBELUM panggilan harga live: analisa membuang koin tidak-naik & `x_follower < 5` sebelum `_mcap_sekarang`; dexpaid menyaring `COALESCE(x_follower,0) >= 5` di WHERE. Kuota Dexscreener/RPC tidak dibakar untuk koin yang tak akan tampil.
- Analisa tampil NAIK-saja, tapi counter rezim `naik/turun/datar` tetap dihitung dari populasi PENUH — belijual memakai breadth rezim ini sebagai pembagi; jika populasi dipangkas, makna rezim belijual berubah.
- "audi" = kolom `x_follower` di tabel `koin` (`/root/solscan/data/solscan.db`) = audiensi akun X.

## Pitfall
- Log pm2 TANPA tanggal: jam pada baris log bukan bukti hari ini. Bukti keadaan = mtime berkas/DB + banner start terakhir.
- `_angka(None)` mengembalikan None — selalu `(x or 0)` sebelum perbandingan; `None < int` melempar TypeError dan mematikan siklus hitung (502 di panel).
- Filter ketat `akhir > awal`, bukan `>=`: satu snapshot membuat koin "naik" dan lolos filter padahal tidak pernah naik.
- Verifikasi payload panel pakai kunci yang BENAR (analisa: `rincian`, bukan `koin`) — salah kunci membuat sistem tampak rusak padahal tidak.
