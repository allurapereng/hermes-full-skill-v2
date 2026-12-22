# Scanner stonkfun.xyz tanpa X (per-source override)

**Permintaan operator:** scanner BARU dengan sistem sama persis, tapi khusus koin dari
sumber `stonkfun` cukup syarat **DOMAIN** — dibuat ≤ 2 bulan & belum pernah dipakai CA
mana pun. Akun X **tidak wajib**. Notif persis sama, anti-rug tetap, monitoring
pump-dump & pencari wallet jahat tetap jalan.

## Prinsip: SATU saklar, bukan fork kode

Jangan bikin jalur scanner kedua. Pakai **override per-sumber** lewat config:

```json
"tanpa_x": ["stonkfun"],
"awal":        { "khusus": { "stonkfun": { "wajib_x": false, "max_umur_hari": 60 } } },
"layak_khusus":{ "stonkfun": { "wajib_x": false, "domain_maks_hari": 60 } }
```

`tanpa_x` = daftar sumber yang X-nya dilepas. Sumber lain (pumpfun/pumpportal/RH)
nol berubah — ini yang wajib dibuktikan dengan uji A/B.

## 3 titik patch

1. **`gates/awal.py` (gerbang utama)** — setelah baca `max_hari/wajib_web/wajib_x`,
timpa dari `cfg["khusus"][te.source]`. Kalau X tidak wajib, sebab lolos jangan
mencetak `X @None` — pakai cabang `" · X: tidak ada (sumber tanpa-X)"`.
2. **`gates/layak_beli.py` (notif grup LAYAK BELI)** — `maks`/`maks_x` ditimpa dari
`layak_khusus[source]`; `_wajib_x = (_src not in tanpa_x) and bool(_kj.get("wajib_x", True))`;
kalau `_wajib_x` false → `s2 = True` (X cuma informasi), tapi **domain tetap digerbang**
(umur + belum-dipakai). Simpan `wajib_x` di dict kembalian supaya kelihatan di log.
3. **`sim/syarat.py` (filter beli/paper trade)** — `_susun(..., x_wajib=True)`; kalau
`x_wajib is False` → `x_ok = True` + ganti label syarat 5 jadi
`"Website belum dipakai CA mana pun (sumber tanpa-X)"`. Panggil dengan
`x_wajib=not _tanpa_x(orch, te)`, dan taruh helper `_tanpa_x(orch, obj)` di module-level
(kedua call-site butuh, jangan bikin variabel lokal di dua tempat).

## Bukti wajib (jangan cuma klaim)

- Uji A/B offline ke `gates/**: koin SAMA, sumber `stonkfun` vs `pumpfun` — harus terlihat
  `wajib_x=False` vs `True`; kasus koin tanpa X: stonkfun lanjut ke cek domain (gugur
  karena umur domain / RDAP 404), pumpfun gugur `tanpa akun X`.
- Uji pakai koin NYATA: feed `https://www.stonkfun.xyz/api/launches` **tidak punya field
  `uri`/metadata** — URI didapat dari `StonkfunEar._uri_onchain(mint)` (getAccountInfo
  base64 + regex `https?://`). Jangan bikin fetcher baru, pakai method ear.
- Cek cakupan: `data/lolos.json` punya field `sumber`; irisan mint stonkfun dengan
  `data/layak.jsonl` membuktikan koin stonkfun benar-benar masuk daftar LAYAK BELI
  (notif grup).

## Jebakan

- **Patch guard kena 2x**: baris `maks_x = float(self._a("layak_x_maks_hari", 60) or 60)`
  ada di `nilai()` DAN di logger `loop()`. Sertakan baris komentar di atasnya sebagai
  penambat unik, jangan pakai baris tunggal.
- **Harness uji jangan salah lapor**: `ok = (r["lolos"]==harap) and syarat5["ok"]` bikin
  kasus harapan-GAGAL selalu "GAGAL" — cek `syarat5` sesuai harapan per kasus.
- Monitoring pump-dump (`_rekam_mcap` → `pantau_scan` + `_muat_lolos()[:60]`) dan 3 jalur
  wallet jahat (pemegang / pembeli-awal / fresh) itu **source-agnostic** — begitu koin
  lewat gerbang, otomatis ikut. Tidak perlu patch khusus, cukup dibuktikan.
