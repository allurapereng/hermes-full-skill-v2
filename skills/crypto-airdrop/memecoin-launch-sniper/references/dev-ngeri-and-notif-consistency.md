# DEV NGERI + konsistensi notif (naik-awal vs JOS vs layak)

## 1. Tanda DEV NGERI

Ambang: `layak_top1_ngeri_pct` (config `config/sniper.json`, bawaan **65**).
Arti: **satu** pemegang pegang >= ambang persen -> gampang di-dump dev.

Dihitung di `layak_beli._tutup()` dari field `terbesar` (persen pemegang
terbesar). Sumbernya `info_pemegang(mint, kecuali=[kurva], saring_nol=True)`
-> akun saldo NOL dan akun kurva bonding DIBUANG; kalau tidak, kurva kehitung
sebagai pemegang terbesar dan top1 jadi 100% palsu.

### Biar muncul di SEMUA notif

Jangan tempel baris DEV NGERI satu-satu di tiap notif. Taruh di
**`Orchestrator._blok_koin()`** -- blok bersama yang sudah dipakai ~12 titik
notif (LOLOS SCAN, layak, naik-awal, RH, sapu pantauan, dst). Selain itu ada
satu jalur yang TIDAK lewat `_blok_koin` (`_notif_naik_awal` saat `v is None`),
jadi di situ barisnya ditulis terpisah dan angkanya dikirim lewat kunci
`terbesar` dari `naik_awal`.

## 2. Jebakan satuan: acuan itu MCAP, bukan HARGA

`bot._acuan_catat(mint, v)` menyimpan **MCAP** (lihat `_acuan_catat`: nilai yang
dikirim = `mc` mcap USD). `bot._acuan_ambil(mint)` mengembalikan mcap itu.

BUG yang pernah kejadian: `jos_naik._harga_awal()` memakai nilai itu lalu
dibagi dengan `harga` kurva (~1e-5) -> rasio selalu ~-100% -> **JOS NAIK tidak
pernah nyala** (log `notif 0` terus, dan baris `[JOS] pantau X · harga rilis
3872.15...` -- angka mirip mcap, itulah petunjuknya).

Aturan: **bandingkan mcap dengan mcap**. `naik = mcap_kini / acuan_mcap - 1`.
Jangan pakai `mcap.awal_dari(k)` sebagai cadangan -- itu HARGA (satuan beda).
Kalau acuan kosong, pakai pembacaan mcap pertama.

## 3. Koin LAYAK jangan dilabeli "TIDAK LAYAK BELI"

`naik_awal` (pengamat 50 detik, SEMUA koin) dulu selalu menempel label
"TIDAK LAYAK BELI". Akibatnya koin yang justru ada di daftar LAYAK BELI (dan
naik) dapat notif yang salah, padahal seharusnya masuk "KOIN JOS NAIK".

Perbaikan: di titik kirim `naik_awal`, panggil `bot.layak.nilai(te, v)`:
- `layak == True`  -> `_alihkan_jos()`: panggil `bot.jos.notif(te, info, naik,
  mcap_usd, pemegang, umur)` (detail sama seperti notif LAYAK BELI + baris
  kenaikan) dan **jangan** kirim notif TIDAK LAYAK. Sebelum itu, buang koin dari
  `jos.antre` supaya tidak dobel dengan pemantau JOS sendiri.
- `layak == False` -> notif lama tetap jalan (memang bukan sinyal beli).

## 4. Saklar matikan jalur "pantau 120 detik -> beli"

Config `mcap_rute_aktif: false` mematikan seluruh jalur itu: `_rute_mcap()`
langsung `return` (tidak ada koin ditahan/diantre) dan `_worker_mcap()`
mengosongkan `self.tunggu` + tidur. Efek: notif "NAIK DARI HARGA ACUAN
-- SIAP DIBELI" dan `[MCAP-LOLOS]` hilang. Bisa dihidupkan lagi lewat panel
(baca config tiap loop, **tanpa restart**).

## 5. Cara uji tanpa jaringan

```python
from sniper.orchestrator import Orchestrator      # nama kelas = Orchestrator
B = Orchestrator.__new__(Orchestrator)
B.cfg = json.load(open("config/sniper.json"))
baris = B._blok_koin(te_palsu, v_palsu)           # te/v = types.SimpleNamespace
```
`_blok_koin` murni bikin teks -> cukup namespace palsu (`symbol, name, mint,
source, raw` untuk `te`; `x_handle, domain, gates, score, holder_extra` untuk
`v`). Tidak menyentuh jaringan sama sekali.
