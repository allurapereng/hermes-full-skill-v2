# Risk matrix — penilaian cepat sebelum merekomendasikan protokol

| Dimensi | Rendah | Sedang | Tinggi |
|---|---|---|---|
| Audit | ≥2 audit top-tier, terbaru | 1 audit, sudah lama | tanpa audit |
| Admin | immutable / timelock panjang | multisig 4/7+ | EOA tunggal |
| Likuiditas | dalam, tersebar | sedang | tipis, terpusat |
| Umur | >2 tahun, tanpa exploit | 1-2 tahun | <6 bulan |
| Oracle | banyak sumber | 2 sumber | oracle tunggal |
| Exit | instan, tanpa lock | antrean pendek | lock/queue panjang |

**Aturan:** 2 dimensi "Tinggi" = sebut eksplisit sebagai **spekulatif**, bukan core. 1 dimensi Tinggi + sisanya Sedang = maksimal satellite kecil.

Cara cepat mengukur dua dimensi dari data publik (endpoint hidup ada di `alat-data-nyata.md`):

- **Likuiditas** → `api.llama.fi/tvl/<protokol>` (TVL protokol) dan `yields.llama.fi/pools` (tvlUsd per pool). TVL protokol besar tapi satu pool mendominasi = terpusat.
- **Umur/insiden** → riwayat exploit/bug di halaman protokol + repo; cek tanggal audit.
- **Admin keys** → halaman governance/docs; cari "timelock", "multisig", "upgradeable proxy".
- **Oracle** → docs: berapa sumber harga, apakah single feed (mis. hanya satu pasangan) atau agregator.
