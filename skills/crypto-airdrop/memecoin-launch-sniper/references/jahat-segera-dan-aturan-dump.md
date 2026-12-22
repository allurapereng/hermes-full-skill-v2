# Cek wallet jahat SEGERA + aturan dump retroaktif (pelajaran 9-10 Okt 2026)

## 1. Masalah: peringatan BOT JAHAT telat
Cek wallet jahat dulu HANYA jalan di `_sweep_jahat()`: tiap **120 detik**, cuma
**4 koin/sapu**, kuota `pembeli_cek_max`=2 dan `fresh_max_sapu`=2. Koin yang
dapat notif bisa nunggu menit-an sebelum peringatan keluar.

Perintah operator: peringatan wallet jahat harus jadi **notif paling depan**,
keluar **1-2 detik setelah notif koin** — bukan nunggu.

## 2. Solusi: `_cekJahatSegera(te, v, aman=False, label="")`
Dipanggil dari `_on_token` begitu koin **lolos gerbang** (`v.passed`), dan dari
`_notif_naik_awal` untuk koin NAIK (tidak layak beli). Tiga jalur jalan
**BARENGAN** (`asyncio.gather`) di dalam `asyncio.Semaphore(jahat_segera_paralel)`:

| jalur | fungsi | arti |
|-------|--------|------|
| `pemegang` | `_cekJahatPantau` | wallet jahat masih pegang koin sekarang |
| `pembeli` | `_cekJahatPembeli` | wallet jahat ada di PEMBELI PALING AWAL (jejak tx) |
| `fresh` | `_cekJahatFresh` | pembeli #1/#2 wallet baru sekali-pakai |

Hasil per jalur disimpan bernama (`_res = {"pemegang":bool,"pembeli":bool,"fresh":bool}`)
— **dipakai apa adanya** di notif AMAN, jangan hardcode "bersih".
Dedupe per-mint (`_js_sudah`, cap 5000). Log: `[JAHAT-SEGERA] <sym> — 3 jalur kelar 17.9s · ☠️ ADA WALLET JAHAT`.

Measured: kelar **14-23 detik** (vs 120s+ dulu). Tiap jalur mengirim notifnya
SENDIRI begitu selesai → peringatan tercepat keluar jalan duluan, tanpa nunggu gather.
Config: `jahat_segera` (True), `jahat_segera_paralel` (6).

Gerbang beli TIDAK dilonggarkan — ini murni mempercepat peringatan.

## 3. Notif AMAN (`_notif_aman`)
Hanya dikirim kalau **ketiga jalur bersih** (`not _kena and aman`). Isi:
baris hasil per jalur (jujur: ✅ bersih / ☠️ ada / ⚪ tidak dijalankan) + **profil
pembeli #2** (umur jam, jumlah tx, jumlah token dipegang) dari `chains/fresh.profil`
+ total daftar jahat. Config: `aman_notif` (True).
Script uji jalur asli: `tools/uji_aman.py` (RPC nyata, kirim ke Telegram).

## 4. Aturan dump retroaktif — `pumpdump_aturan` sekarang 3 aturan
```json
[{"atas": 7000, "bawah": 3800, "detik": 40},
 {"atas": 10000, "bawah": 4000, "detik": 60},
 {"turun_pct": 49, "detik": 60}]
```
- Aturan 1-2: pump&dump klasik (mcap naik >= X lalu jatuh < Y dalam N detik).
- Aturan 3 (`turun_pct`) → `periksa_turun()`: koin **minus >= 49% dalam 60 detik
  TANPA PERNAH NAIK**. "Tanpa pernah naik" = puncak masih dalam toleransi 5%
  dari sampel pertama; kalau sempat naik > 5% dulu, aturan TIDAK kena (biar tidak
  salah tuduh koin yang cuma koreksi setelah naik).

Yang ditandai = **pembeli #1 & #2** (`DT.pembeli_awal(mint, jumlah=2)`) → masuk
`data/wallet-jahat-auto.json` sumber `pumpdump` + notif Telegram.

Perekam mcap (`_sweep_pumpdump`) WAJIB mencakup **semua koin LAYAK BELI**:
`pantau_scan[:40]` + `_muat_lolos()[:60]` (dedup, cap 80, `harga_many` dibagi 40/batch).
Tanpa ini aturan dump cuma mengawasi koin skor-rendah, koin layak beli lolos.
Setelan: `pumpdump_rekam_sec=15`, `pumpdump_cek_sec=90`.

## 4c. SATU NOTIF PER KOIN PER KEJADIAN (perintah juragan muda 10 Okt 2026)

Sebelumnya satu koin bisa memicu 3-4 pesan berbeda (NAIK, AMAN, INDIKASI RUG, ☠️ BOT JAHAT)
— bikin grup penuh dan operator ga bisa baca. Aturannya sekarang: **satu koin = satu pesan
per kejadian**, semua verdict dijahit ke notif utamanya.

**a. Status anti-rug masuk notif utama** (`_status_rug(v)`, orchestrator):
- bersih kanan `v.gates['g6_antirug']['ok'] is True` -> `✅ koin sudah melewati indikasi anti-rug`
- ada indikasi -> `🚨 <b>INDIKASI RUG</b> — <reason>`
Dijahit di notif NAIK (`_notif_naik_awal`) dan notif LAYAK BELI (`layak_beli.notif`).
Notif RUG mandiri (`_catat_rug`) judulnya menyesuaikan: kalau cuma anti-rug yang gagal
(gerbang lain lolos) -> `⚠️ LAYAK BELI TAPI INDIKASI RUG`, kalau bukan -> `🚨 COIN INDIKASI RUG`.

**b. Hasil scan bot jahat ikut dijahit** — kuncinya `_cekJahatSegera(..., kembali=True)`:
- mode normal: notif ☠️/AMAN dikirim sendiri
- mode `kembali=True`: TIDAK kirim, tapi **mengembalikan** `(kena, daftar_teks)`
- per-mint capture: `self._js_tangkap = {mint: [teks,...]}`, dipakai `_kirim_atau_tangkap()`
  yang menggantikan `await self._notif(...)` DI DALAM 3 builder jahat
  (`_notif_jahat_pantau`, `_notif_jahat_fresh`, `_notif_jahat_pembeli`).
  Per-mint (bukan satu list global) supaya dua koin yang discan barengan tidak saling tukar teks.
- hasil juga disimpan `self._js_hasil[mint] = (ts, kena, teks)` (TTL 900 detik) supaya notif
  LAYAK BELI bisa menempelkannya lewat `_status_jahat(mint)` tanpa nunggu.

**c. URUTAN WAJIB di `_notif_naik_awal`:** bangun isi pesan -> **await scan (kembali=True)**
-> jahit baris ☠️/✅ -> baru `await self._notif(...)`. Kalau kirim dulu baru scan, barisnya
nempel SETELAH pesan terkirim (tidak pernah muncul) — ini bug yang sempat kejadian.
Timeout `satu_notif_tunggu` (default 12s): kalau scan belum kelar, notif tetap dikirim dan
scan dilanjutkan sebagai task (peringatan ☠️ bisa nyusul) — jangan pernah menahan notif
sampai tak terbatas.

**d. Jalur NAIK tidak lagi kirim notif AMAN terpisah** (`aman=False`): notif AMAN cuma untuk
koin yang LULUS layak beli. Koin naik sudah dapat baris `✅ scan aman` di pesan yang sama.

Uji: `tools/uji_satu_notif.py` (3 bagian: NAIK+bersih, NAIK+indikasi, judul RUG mandiri) dan
`tools/uji_gabung_jahat.py` (kasus ada bot jahat vs bersih — jalur jahat dipalsukan, nol jaringan).

## 4b. PERSEMPITAN CAKUPAN NOTIF ☠️ (perintah juragan muda 10 Okt 2026)

Aturan: notif ☠️ BOT JAHAT **bukan untuk semua token yang discan**. Hanya dikirim kalau koin:
(a) **LULUS layak beli** (`v.passed` True / lane `"layak beli"`), ATAU
(b) **lane NAIK** — koin tak layak beli tapi naik, label `"naik (tidak layak beli)"`.

Koin yang cuma lewat jalur `"gugur gerbang (launchpad lain)"` atau sapu
`"pantau skor rendah/dibuang"` **TIDAK dikirimi ☠️** walau walletnya jahat (tetap
dihitung 3 jalurnya supaya notif AMAN jujur).

Implementasi (pola yang dipakai, gampang dipakai ulang):
- helper statis `_boleh_jahat_notif(asal, v)` → True kalau `"naik"`/`"layak beli"` ada di
  string `asal` ATAU `getattr(v, "passed", False)`;
- pagar ditaruh TEPAT SEBELUM `await self._notif(...)` di `_notif_jahat_pantau` &
  `_notif_jahat_pembeli` (bukan di awal fungsi — hasil scan harus tetap dikembalikan
  supaya notif AMAN tidak ikut hilang), plus log `[JAHAT-SARING]` biar kelihatan tertahan;
- lane diteruskan dari `_cekJahatSegera` ke 3 sub-jalur lewat argumen ke-4:
  `"SEGERA · " + (label or "gerbang")`.

Uji tanpa Telegram: `tools/uji_jahat_persempit.py` (monkeypatch `o._notif` jadi penghitung,
5 kasus lane → harap GAGAL/LULUS). Hasil acuan: 5/5 LULUS.

## 5. Pitfall yang ketemu saat kerja ini
`_cekJahatPembeli` memanggil `_notif_jahat_pembeli(..., "jumlah_sig": hs.get("jumlah_sig"))`
padahal variabel `hs` TIDAK ADA di scope itu → `NameError` tiap kali wallet jahat
ketemu di pembeli awal → **notif itu tidak pernah terkirim**. Ganti ke nilai yang
ada di scope (`len(kena)`). Selalu `grep -n` variabel yang dipakai di dict notif.

Pitfall lain: log `"[AMAN] ... notif AMAN terkirim"` dulu diucapkan SEBELUM kirim →
padahal notif bisa dibatalkan saring wajib. Sekarang `_notif_aman` mengembalikan bool dan
pemanggil baru mencatat kalau True. Jangan pernah log "terkirim" sebelum kirimannya sukses.
