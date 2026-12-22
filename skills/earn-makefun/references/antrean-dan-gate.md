# Antrean submit & gate: pola satu-penulis + status nyata

Dipakai saat beberapa proses otonom (mesin builder, pabrik entri, retry, pengirim antrean) berbagi satu
berkas state JSON dan satu kuota submit.

## 1. Masalah yang dicegah

Beberapa proses melakukan `json.load` → ubah → `json.dump` pada berkas antrean yang sama. Proses yang
selesai belakangan menimpa hasil proses lain, sehingga entri yang baru lolos gerbang kualitas **hilang
tanpa error**: mesin tetap `online`, laporan tetap "siap", tapi antrean mengecil. Gejalanya sulit dilihat
karena setiap proses melaporkan sukses untuk dirinya sendiri.

## 2. Modul penulis tunggal (flock + replace atomik)

```python
import fcntl, json, os
PATH = "<dir>/ANTREAN-SUBMIT.json"
LOCK = "<dir>/.antrean.lock"

def _tx(fn):
    with open(LOCK, "w") as k:
        fcntl.flock(k, fcntl.LOCK_EX)
        try:
            try:
                a = json.load(open(PATH))
            except Exception:
                a = []
            hasil = fn(a)
            tmp = PATH + ".tmp"
            with open(tmp, "w") as f:
                json.dump(a, f, indent=1, ensure_ascii=False)
            os.replace(tmp, PATH)      # atomik: pembaca tidak pernah lihat berkas setengah jadi
            return hasil
        finally:
            fcntl.flock(k, fcntl.LOCK_UN)
```

API yang dipakai semua proses: `ambil()` · `tambah(item)` (idempoten per `slug`, memperbarui field baru tanpa
menimpa `percobaan`) · `hapus(slug)` · `perbarui(slug, **kw)`.

Aturan: **tidak ada** `json.dump(...ANTREAN...)` di luar modul ini. Setiap penulis baru = bug antrean baru.

## 3. Gate "sudah pernah dikirim" harus bertanya ke server

Ledger lokal mencatat **pengiriman**, bukan **hasil**. Entri bisa berstatus `failed` di server (gate menolak)
walau ledger menulis `KIRIM` — memakai ledger sebagai daftar selesai membuat entri berbayar berhenti dicoba
tanpa terlihat.

```python
sid = submission_id_terakhir(slug)          # dari ledger
status = GET /api/submissions/<sid> → status

if status in ("failed", "cancelled") or os.environ.get("MESIN_ULANG") == "1":
    boleh_ulang = True                      # Force_Last: entri terbaru menggantikan yang lama
elif sid:
    boleh_ulang = False                     # finished/queued = sudah valid, jangan ganggu
```

Bila status tidak terbaca (jaringan/API), perlakukan sebagai **sudah valid** (jangan ulang) supaya tidak
membakar kuota; override manual hanya lewat `MESIN_ULANG=1`.

## 4. Urutan yang benar di dalam builder

1. Bangun deliverable → `check` sampai 0 fail.
2. **Baca judul final** (`TITLE.txt`) — sebelum cabang antre.
3. Cabang `MESIN_TANPA_SUBMIT=1`: tulis hasil `ANTRE` + `check_pass/check_fail/check_log` lalu `tambah()` ke antrean.
4. Cabang submit: kirim, verifikasi `GET /api/submissions/<id>`, `hapus()` dari antrean hanya setelah diterima.

Menaruh pembacaan judul setelah cabang antre = semua entri antre membawa judul brief; kesalahan ini tidak
memunculkan error apa pun, hanya kehilangan seluruh kerja judul.

## 5. Pemeriksaan cepat setelah perubahan

- `python3 antrean.py daftar` → jumlah entri + `check_pass/check_fail` tiap entri (harus 0 fail).
- Tulis entri uji dari dua proses bersamaan; keduanya harus muncul (tidak ada yang hilang).
- Restart semua mesin yang menulis antrean setelah modul diganti — proses lama masih memegang kode lama.
