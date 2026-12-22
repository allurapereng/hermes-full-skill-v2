# SCAND — analisa satu CA manual (`/scand`, permintaan bos ku)

## SCAND — analisa satu CA manual (`/scand`, permintaan bos ku)

Halaman `http://<ip>:8080/scand` (rute di `web/panel.py`, halaman `web/scand.html`,
mesin `app/scand.py`): tempel CA -> laporan EYE yang SAMA dengan notifikasi
(fungsi `tampilan.cek_audit` + `tampilan.rangkai`), plus kotak angka kunci, tabel
14 baris audit, dan blok "sumber & waktu" per panggilan.

- **Deteksi jaringan dari bentuk CA**: `0x`+40 hex -> Robinhood (pons),
  base58 -> Solana. Jangan biarkan satu jalur menebak: `manual.paksa_scan`
  untuk CA 0x tetap menghasilkan header `· SOLANA`, nama `?`, dan liq kosong
  karena `ambil_pasar` memakai Dexscreener yang TIDAK punya pair Robinhood.
  Untuk EVM wajib lengkapi sendiri: `robin.pasar` (nama/simbol/liq/mcap/harga/
  quote_eth), `pons.sosial` (domain/X/TG), `hood.audit` (mint/freeze/owner/proxy),
  `hood.pemegang` (holders/top10), `shrine_meta.kurva` (graduated/phase/pajak).
- **Tanda tangan fungsi BERBEDA: `robin.pasar(mint)` vs `pons.sosial(client, mint)`.**
  Menyeragamkan semuanya lewat satu pembungkus `jalan(fn)` yang mengirim `client`
  membuat `robin.pasar` dan `hood.pemegang` gagal di dalam `except` -> nama,
  likuiditas, dan holders kosong padahal halamannya tampak normal (200, tanpa
  galat). Selalu beri lambda eksplisit per fungsi.
- **Skor WAJIB `skor2.hitung()`**, bukan `skor.hitung()`: koin yang sama pernah
  tampil 37 di alat manual dan 62 di notifikasi — satu koin tidak boleh punya dua
  skor. `skor2` butuh `evm_proxy` (dari `hood.audit.proxy`) supaya dimensi
  keamanan mencapai 30/30.
- **Bonding Robinhood**: `quote_eth / 3.9 * 100` (verifikasi: 1,68 ETH -> 43,1%
  sama dengan notifikasi). Angka `1,68` adalah cadangan ETH kurva, bukan likuiditas.
- **Render Telegram-HTML di web**: `tampilan.rangkai()` mengeluarkan `<b>/<i>/<code>/<a>`.
  Escape seluruh teks dulu, lalu izinkan KEMBALI hanya tag itu — jangan pakai
  innerHTML mentah (nama token bisa memuat `<`).
- Uji akhir harus lewat browser sungguhan (isi input, klik ANALISA, baca
  `#hasil`), bukan cuma `curl` ke API: terukur 1,7 detik, 14 baris audit,
  16 kotak angka.

