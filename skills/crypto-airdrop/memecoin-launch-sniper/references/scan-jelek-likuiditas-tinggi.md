# SCAN "KOIN JELEK LIKUIDITAS TINGGI" (hoodsniper)

Perintah juragan muda: koin yang **SUDAH GUGUR** dari scan Solana (tidak layak beli)
TAPI punya **likuiditas di atas $5.000** harus tetap dikabari ke grup — label
**KOIN JELEK LIKUIDITAS TINGGI**, kerangkanya sama persis dengan notif LAYAK BELI.
(**bukan** rekomendasi beli; gerbang beli tidak disentuh).

## Status
**MATI sejak 10 Okt 2026 sore** atas perintah operator (`jelek_notif: false` di
`config/sniper.json` + `pm2 restart hoodsniper`). Kodenya tetap utuh — nyalain lagi
cukup balikin `jelek_notif: true` lalu restart. Verifikasi setelah dimatikan:
0 baris `[JELEK]` di log, notif LAYAK BELI tetap normal.

## Titik sambung
Semua di `sniper/gates/layak_beli.py` kelas `LayakBeli`:

1. `__init__` — state: `antre_jelek[]`, `jelek_sudah=set()`, `n_jelek`, `_jelek_cek[]`
   (batas laju), `_jelek_kirim` (stempel jeda).
2. Jalur nilai: setelah `info = self.nilai(te, v)` →
   `if not info.get("layak"): await self._timbang_jelek(te, v, info); return`.
3. `_timbang_jelek(te, v, info)` — saringan: `jelek_notif` hidup, chain == solana,
   belum pernah ditinjau (`jelek_sudah`), batas laju `jelek_tinjau_per_menit`,
   lalu `ang = await self._angka(te)`; `liq > jelek_liq_usd` → masuk `antre_jelek`.
4. `_notif_jelek(...)` — panggil `self.notif(te, v, info, label="KOIN JELEK
   LIKUIDITAS TINGGI", tambahan=[...], kuat=False, kaki=False)` + catat
   `data/jelek-liq.jsonl`.
5. `loop()` — jalur JELEK diambil lebih dulu, dengan jeda `jelek_notif_jeda_sec`.

`notif()` kini punya saklar tampilan: `label`, `tambahan`, `kuat` (menyalakan baris
LAYAK BELI KUAT), `kaki` (kaki "Koin baru yang bersih" vs "Koin ini GUGUR ...").
Baris ✅ website/akun X jadi kondisional: kalau gugur → `❌ ... tidak lolos syarat —
<alasan>`. Label jalur jahat ikut menyesuaikan (`koin lolos layak beli` vs
`koin gugur — likuiditas tinggi`) supaya tidak menyesatkan di notif jelek.

## Sumber likuiditas — JANGAN ambil dari verdict
`g6_antirug` **tidak menyimpan** liq/mcap. Ambil dari `self._angka(te)`
(kurva pump.fun dulu, DexScreener cadangan).

## Config (`config/sniper.json`)
```json
{"jelek_notif": true, "jelek_liq_usd": 5000.0,
 "jelek_tinjau_per_menit": 15, "jelek_notif_jeda_sec": 15}
```
Batas laju + jeda wajib ada: grup pernah kena **beku Telegram** karena volume notif.

## Uji
- `tools/uji_jelek.py` — 19/19 lulus (ambang, sekali per mint, chain non-solana,
  isi notif, regresi jalur LAYAK BELI).
- Uji live mint nyata dari `data/analisa-layak-2puncak.jsonl` (liq_kini > 5000):
  5 koin nyata masuk antrean, notif dirender lengkap.
- Bukti grup live: `[JELEK] notif QCAT · liq $60,729` → `[notif] TERKIRIM ke grup
  (total 2) — 💎 KOIN JELEK LIKUIDITAS TINGGI` (dipakai juga untuk REEFY/RAVEN/Tschuna).

## Pelajaran
- Kerangka notif dipakai ulang lewat parameter, **jangan** bikin fungsi notif kedua —
  kalau kerangka diduplikasi, format grup bakal beda dan operator langsung lihat.
- Notif baru apa pun ke grup WAJIB punya batas laju + jeda: Telegram bisa membekukan
  kiriman grup berjam-jam (retry_after sampai 7.770s) kalau lajunya terlalu galak.
