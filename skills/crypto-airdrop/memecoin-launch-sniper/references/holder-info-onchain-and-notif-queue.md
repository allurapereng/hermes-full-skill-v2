# Info holder on-chain & ketahanan notifikasi

## 1. Info pemegang (holder) untuk koin yang BARU lahir

Jupiter (`tokens/v2/search` → `holderCount`, `audit.topHoldersPercentage`) hanya punya data
koin yang sudah terindeks. Koin yang baru beberapa detik muncul = kosong — padahal justru itu
momen snipe. Jalur on-chain:

### Yang GAGAL (jangan diulang)
- `getTokenLargestAccounts` di RPC publik Solana → **HTTP 429** `Too many requests for a specific
  RPC call`. Ini call *indexed* — semua endpoint gratis menolaknya (diuji: publicnode 403 "indexed
  requests require a paid plan", drpc 400 "chain is not available on free plan", ankr 403, 1rpc
  400, omnia 521). Jangan belanja waktu di sini; hanya cocok kalau ada RPC berbayar.

### Yang JALAN (terbukti live)
`getProgramAccounts` dengan filter `memcmp` mint, tanpa `dataSize`:

```
params: [program, {
  filters:   [{memcmp: {offset: 0, bytes: <mint>}}],
  dataSlice: {offset: 64, length: 8},      # field `amount` di tata letak SPL
  encoding:  "base64"
}]
```

- **Jumlah akun yang kembali = jumlah pemegang** (hitungan asli, bukan estimasi).
- Saldo = 8 byte little-endian di offset 64.
- **WAJIB query DUA program:** `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA` (SPL klasik) **dan**
  `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb` (Token-2022 — dipakai pump.fun). Query satu
  program saja = setengah data hilang tanpa error.
- Jangan pasang filter `dataSize: 165`: akun Token-2022 bisa punya ekstensi sehingga ukurannya bukan
  165 dan filternya membuang akun yang sah.
- Uji cepat: mint ngawur → balas `result: []` (tangani sebagai "belum ada pemegang", jangan crash).
  Koin lama yang akunnya sudah ditutup juga `[]` — normal, bukan bug.

### Akun kurva/pool WAJIB dibuang
Kalau tidak, kurva bonding yang masih memegang sisa supply kehitung sebagai "holder terbesar" dan
`top10` meleset (bisa tampak 🔴 padahal sehat). Buang akun kurva **dan ATA-nya**:

```python
Pubkey.find_program_address(
    [bytes(owner), bytes(<program token>), bytes(mint)],
    Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL"))
```

Hitung ATA-nya untuk KEDUA program token; alamat kurva mentah (`te.bonding_curve`) juga dibuang.

### Ambang bacaan yang masuk akal
`top10 ≤25%` 🟢 · `≤40%` 🟡 · `>40%` 🔴. Selalu tulis juga **pemegang terbesar (%)** dan
**jumlah akun** — operator memakainya untuk menilai risiko dump, bukan sekadar skor.
Kalau `.ok` false, tulis apa adanya (`pemegang belum kebaca (…)`) — jangan tampilkan angka nol
seolah-olah datanya ada.

## 2. Notifikasi: tidak boleh hilang, tidak boleh dihapus

Operator memakai pesan notifikasi sebagai **layar pantau manual** — tiap koin yang lolos filter
harus benar-benar sampai dan **tetap ada** di chat.

- **Tidak ada satu pun pemanggilan `deleteMessage` di seluruh proyek.** Verifikasi dengan grep,
  bukan asumsi. Notif juga harus memakai pengirim yang TIDAK menyentuh `msg_id` (lihat pitfall
  notif-ketimpa-menu di SKILL.md).
- **Batas Telegram ~20 pesan/menit per chat, dan pesan yang ditolak HILANG tanpa jejak** — bukan
  antre di server Telegram. Saat beberapa koin lolos bersamaan, sebagian notif bisa lenyap.
  Solusi: `asyncio.Queue` + satu worker pengirim.
  - `notif()` → `put_nowait((teks, kb))`, tidak pernah memblok dan tidak pernah gagal karena limit.
  - worker: kirim satu-satu, jeda ~2,5 detik antar pesan, dan kalau balasan berisi
    `Too Many Requests` / `retry_after` → **tidur lalu ULANG pesan yang sama** (jangan dibuang).
  - hitung `{kirim, tunggu, gagal}` supaya kegagalan pengiriman kelihatan, bukan senyap.
  - antrean dibuat di dalam loop async (bukan di `__init__`) supaya terikat ke event loop yang benar.
- Notifikasi multi-baris: `"\n".join(blok)` — jangan sisipkan **list** Python ke f-string
  (`f"{self._blok_koin(te, v)}"`) karena yang terkirim jadi `['…', '…']`. Ini pernah lolos ke
  produksi dan baru ketahuan saat pesannya diperiksa.
- Isi pesan yang diminta operator untuk tiap koin lolos filter: CA · akun X + **tanggal dibuat** +
  umur + follower · domain + **tanggal didaftarkan** + umur · skor · info pemegang · hasil anti-rug ·
  tautan explorer. Sediakan satu fungsi render blok koin yang dipakai BERSAMA oleh notif lolos,
  notif pantau, notif siap-beli, dan notif sudah-dibeli — supaya format tidak berbeda-beda.
