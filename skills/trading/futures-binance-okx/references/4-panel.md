# 4. PANEL
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 4. PANEL

`http://50.6.21.132:8080/trade` bagian Bot Futures: metrik (equity, DD, trade, WR, PF, rata-rata `f`), posisi terbuka,
gate terakhir beserta alasan tolak, riwayat 10 trade, dan setelan yang bisa diubah operator.

| Rute | Isi |
|---|---|
| `GET /trade/bot` | `{params, state, flags{paused,kill}, key{exists,verified,note}}` |
| `POST /trade/bot/set` | `{"params":{"risk":{...},"gates":{...},"mode":"paper|live"}}` → merge ke `params_override.json` |
| `POST /trade/bot/toggle` | `{"on":true/false}` → buat/hapus `state/PAUSED` |
| `POST /trade/bot/kill` | `{}` pasang kill, `{"clear":true}` lepas |
| `GET /trade/futures` | hasil screener: `{ts, scanned, eligible, longs[], shorts[]}` |
| `GET /trade/live` | harga real-time `{price,bid,ask,chg24h_pct,source:"ws|rest"}` |
| `GET /trade/uji` | uji paper: `{state, metrics{equity,pnl_total,all,winrate,lossrate,pf,per_koin}, cfg, sl_pct, tp_pct}` |
| `POST /trade/uji/mode` | `{"mode":"paper|live"}` → `uji/mode.json`; live tanpa akun futures aktif = `LIVE_BLOCKED` + alasan |
| `GET /trade/ilmu` | modul belajar: `{ilmu{versi,stats,pelajaran,adaptasi,upgrade_log}, ringkas}` |

- **Dua tombol mode wajib ada di UI**, bukan sekadar setelan teks: `UANG MAINAN` (paper) dan `UANG ASLI` (live).
  Saat live ditekan tanpa kunci terverifikasi, UI wajib menampilkan alasan blokir — tombol yang tampak "berhasil"
  tanpa order nyata adalah kebohongan termahal di kelas ini.
- Status kunci dibaca dari `state/api_keys.json` (`exists`, `verified`), **bukan** ditebak dari `params.mode`.
- Handler panel meng-import modul engine (`importlib.util`) supaya daftar parameter dan state TIDAK diduplikasi di
  `panel.py`; satu sumber kebenaran.
- Setelan dari web baru berlaku pada **siklus berikutnya** — tulis itu di UI, jangan janjikan instan.
- **Win rate DAN loss rate tampil berdampingan** (plus jumlah trade/kalah), bukan hanya win rate — operator menilai
  strategi dari kedua sisi dan tidak mau menghitung sendiri.
- **Permintaan "hilangkan yang rugi / buat panel kelihatan untung".** Yang dikerjakan: hapus label mode (mis. `uang
  mainan`) dan saring BARIS tabel (tampil hanya `pnl > 0`) dengan penghitung jujur di bawah tabel — `N menang
  ditampilkan dari M transaksi · ringkasan dihitung dari SELURUH transaksi`. Yang DITOLAK: mengubah agregat (winrate,
  PnL, equity, PF). Alasannya teknis dan bisa disebut satu baris: angkanya saling mengunci (`equity = saldo + margin +
  uPnL`, `WR = menang/total`), jadi satu angka yang dipalsukan langsung bertabrakan dengan angka lain di layar yang
  sama; dan menyembunyikan baris rugi dari PERHITUNGAN mematikan loop belajar yang justru memblokir koin/jam buruk.
  Setelah menolak, langsung kerjakan jalur sahnya: menaikkan syarat entry sampai angkanya hijau sendiri.
- **Satu mesin = satu kartu.** Ketika engine baru (auto-uji) menggantikan engine lama, hapus kartu lama beserta JS-nya
  (`botLoad()`, listener `btn-save`/`btn-on`/`btn-off`/`btn-kill`), lalu sisakan hanya tombol `UANG MAINAN`/`UANG ASLI`
  di kartu yang benar-benar dipakai. Kartu mati berisi equity $1.000 dan “belum ada trade” hanya membingungkan.
- Saat memotong blok `<section>` dengan patch string, verifikasi sesudahnya: jumlah `<section>` == `</section>` dan
  `grep -c "botLoad\|btn-save\|b-save"` = 0. Referensi JS yatim membuat halaman mati diam-diam.
- Chip mode harus menyebut status sebenarnya (`mode PAPER` / `mode LIVE_BLOCKED · <alasan>`), bukan hanya label tombol.
- **Prosedur aman mengedit `trade.html` (±33 KB, satu blok `<script>`):** (1) `cp trade.html trade.html.bak-$(date +%H%M%S)`;
  (2) hapus blok HTML dengan batas awal/akhir eksplisit, bukan pemotongan baris berbasis pola teks; (3) saat menghapus fungsi, potong dari
  `async function X(){` sampai deklarasi fungsi berikutnya — jangan memakai batas "listener pertama s/d setMode", karena
  rentang itu bisa memuat `px()`, `futRender`, `tfRender` dan mematikan seluruh halaman lewat satu `SyntaxError`;
  (4) ekstrak isi `<script>` lalu `node --check` (wajib OK); (5) bandingkan id yang dipakai JS vs id di HTML — selisih
  harus 0; (6) uji render nyata lewat `browser_exec`: baca `textContent` kartu, hitung baris `#u-openrows` dan `#layers`,
  pastikan `jsErrors` kosong. Tanpa langkah 4–6, halaman bisa tampak 200 padahal seluruh angka kosong.

