# Lab web (fixture 8861, tanpa docker)

Lab ini sengaja memakai server Python stdlib: cepat dinyalakan, tidak butuh image, tidak butuh npm install.

## Isi

- `server.py` — tiga rute: `/` (JS menunda 700 ms, `console.log`, `fetch /api`), `/statis` (tanpa JS), `/api`.
  Tanpa rute ini uji dinamis tidak bisa dibuktikan.
- `uji_halaman.py` — skrip uji. Medan `hasil.json`:
  - `status` — kode HTTP akhir; < 400 wajib.
  - `judul` — penanda halaman, untuk mendeteksi port tertukar.
  - `jumlah` — hitungan `--selektor`; dibandingkan dengan `--min`.
  - `konsol` — pesan `console.*` apa adanya (termasuk `error:...404` favicon).
  - `error_js` — exception tak tertangkap; wajib kosong.
  - `request_gagal` — request jaringan gagal beserta alasannya.
- `bukti-positif/`, `bukti-negatif/`, `bukti-statis/` — keluaran nyata yang sudah tercatat.

## Menjalankan

```bash
cd /root/.hermes/labs/skillforge-a/lab-web
(nohup python3 server.py > server.log 2>&1 & echo $! > server.pid)
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8861/
```

## Mematikan

```bash
kill "$(cat server.pid)" && rm -f server.pid
```

## Batas

Fixture hanya menutup satu halaman dinamis dan satu statis. Aplikasi dengan login, unggah berkas, atau
websocket butuh langkah tambahan (simpan `storage_state`, `set_input_files`, ganti mode tunggu).
