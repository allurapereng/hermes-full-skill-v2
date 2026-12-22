# Rotasi sumber RPC ekstra (kunci/URL) di atas provider publik

Tujuan: sumber berbayar/pribadi dipakai LEBIH DULU, dan kalau habis/mati pengecekan tetap jalan lewat provider publik
— tanpa mengubah jalur klasifikasi. Penjadwalan rotasi TIDAK boleh menyentuh arti `unknown`.

## Fakta Admin API QuickNode (diukur)

- `QN_...` adalah **kunci Admin API**, bukan token endpoint. Tidak bisa dipakai sebagai path
  `https://<chain>-mainnet.quiknode.pro/QN_.../` (401), dan host `solana-mainnet.quiknode.pro` bisa NXDOMAIN.
- Base API: `https://api.quicknode.com/v0` · header **`x-api-key`** (Bearer saja ditolak: 401 "Api key is missing under
  x-api-key header").
- Spesifikasi lengkap: `https://www.quicknode.com/api-docs/v0/swagger.json` (75 path: `/v0/endpoints`, security, rate limit, metrics).
- Membuat endpoint: `POST /v0/endpoints` body `{"chain":"ethereum","network":"mainnet"}` → `data.http_url` (token
  sudah menempel di path). Daftar endpoint: `GET /v0/endpoints`.
- **403 `Insufficient permissions` = kunci SAH tapi belum ber-scope** (kalau kunci salah → 401). Jangan buang kunci;
  beri cooldown panjang dan coba lagi berkala. Penyebab lazim: plan belum aktif atau kunci dibuat restricted.
- Kunci ber-scope: tarik endpoint dengan `tools/qn_daftar.py --tulis` (memetakan `chain-network` → slug internal lalu
  menulis `rpc-ekstra.json`).

## Desain rotasi (`app/rpc_ekstra.py`)

- Urutan: kunci 1 → kunci 2 → `url[chain]` → provider publik di `check.py`. Fungsi `_coba_ekstra()` mengembalikan
  `None` bila tak ada sumber, jadi pemanggil langsung jatuh ke provider publik.
- Kunci dibaca dari berkas 0600 satu per baris; URL dari JSON `{"url": {"<chain>": ["..."]}}`.
- Cooldown per sumber di state JSON (tulis atomik `os.replace`): 401/403 600 s · 429 60 s · 5xx 30 s · 4x gagal 1 jam.
  Sumber sehat me-reset `gagal`. Simpan `kode` terakhir supaya UI/laporan jujur.
- Pemetaan kode: `_post` melempar `Gagal("http 403 …")`, jadi kode diambil dengan regex `\b(4\d\d|5\d\d)\b` — jangan
  menyeragamkan semua kegagalan jadi 500 (cooldown jadi salah panjang).
- Denyut/status: `GET /api/rpc` mengembalikan jumlah kunci, URL terpasang, dan daftar cooldown aktif.

## Bukti yang wajib diambil

1. Pasang dua sumber yang pasti gagal (kunci tanpa scope) → jalankan job kecil: baris tetap dinilai provider publik,
   dan `rpc-ekstra-state.json` mencatat `kode` per kunci (403) dengan masa cooldown.
2. Tambahkan satu URL yang hidup di `rpc-ekstra.json` untuk satu chain → jalankan job: `provider` pada baris harus
   `url-<chain>-0`, bukan provider publik (membuktikan urutan benar-benar dipakai).
3. Pastikan `/api/rpc` menampilkan sisa cooldown, lalu bersihkan state bila ingin mengulang uji.

## Jebakan

- **Menguji job kecil saat ada sapuan besar berjalan**: worker tunggal mengambil job `ORDER BY id`, jadi job uji
  mengantre di belakang; pause job besar dulu, resume setelah uji.
- **Kunci di argv atau chat**: simpan 0600, cukup laporkan sidik jari/ordinal.
- **Menyeragamkan seluruh kegagalan jadi satu kode** membuat sumber yang 403 dicooldown lebih pendek dari seharusnya.
- **Menganggap 403 = kunci mati** lalu membuangnya: kunci ber-scope bisa diaktifkan pemilik tanpa mengganti kunci.
