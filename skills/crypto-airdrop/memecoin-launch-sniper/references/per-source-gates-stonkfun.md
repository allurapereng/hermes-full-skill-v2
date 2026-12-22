# Gerbang per-sumber: stonkfun tanpa X, ganti domain ≤10 hari

Kasus nyata hoodsniper (8 Okt 2026). Satu bot, dua sumber Solana:
pump.fun (`logsSubscribe`) dan stonkfun/Raydium LaunchLab (`/api/launches` polling).

## 1. Metadata stonkfun ≠ metadata pump.fun (jebakan paling mahal)

`/api/launches` TIDAK memuat sosial/website. Metadata harus dibaca on-chain
dari akun mint (Token-2022 + ekstensi TokenMetadata) → ambil URL di dalamnya →
baru fetch JSON-nya.

**Kenyataan lapangan: koin stonkfun praktis TIDAK PUNYA WEBSITE.**
Dari 12 koin terbaru: **0 punya domain beneran**. Isi field `website`:

```json
{"extensions": {"website": "https://www.stonkfun.xyz/", "twitter": "https://x.com/DarkSwapApp"}}
{"external_url": "https://www.stonkfun.xyz/"}
{"extensions": {"website": "https://x.com/staccoverflow"}}   <- link X, bukan situs
```

Konsekuensi: kalau gerbang domain dibuat **wajib ada**, stonkfun = **nol total**
(yang lolos cuma koin yang kebetulan naruh link situs asli di deskripsi).
Jangan bikin aturan yang mematikan sumber yang baru saja dilonggarkan —
tes dulu berapa dari N koin yang punya field itu sebelum memasang syarat "wajib".

## 2. Wajib masuk daftar-buang: host sosial

`domain_of()` mengambil `meta["_web"]`. Kalau `x.com` / `twitter.com` tidak ada
di `_HOST_SIMPAN`, token yang `website`-nya cuma link X akan dianggap punya
"domain situs" = `x.com`. Akibatnya: umur domain diukur dari umur x.com (tua →
reject), indeks reuse tercemar baris `x.com`, dan alasan gugur jadi menyesatkan.

```python
# _HOST_SIMPAN — wajib ada
"x.com", "twitter.com", "t.co", "t.me", "telegram.me", "discord.gg", "discord.com",
```

Host yang harus dibuang lainnya: `irys.xyz`, `arweave.net`, `j7tracker.io`,
`ipfs.io`, `pinata.cloud`, launchpad (`pump.fun`, `stonkfun.xyz`, `bonk.fun`).

## 3. Pola gerbang per-sumber

`TokenEvent` sudah punya bidang `source` (`pumpfun` | `stonkfun` | `pons`).
Pasang override SETELAH ambang dibaca, SEBELUM gerbang jalan:

```python
_src = str(getattr(te, "source", "") or "").lower()
self._sf = (_src == "stonkfun")
self._g1_dilangkahi = bool(self._sf and self._g("sf_skip_x", True))
if self._g1_dilangkahi:
    need_x = False                                   # gerbang umur X dibuang
if self._sf:
    need_d = True                                    # domain wajib dicek
    max_d = float(self._g("g2_max_days_sf", 10))     # ambang khusus
```

Sesudah `v.gates.update({...})`, tulis ulang gerbang yang dilangkahi biar panel
menampilkan alasannya, bukan "nonaktif":

```python
if getattr(self, "_g1_dilangkahi", False):
    v.gates["g1_x"] = {"ok": True, "dilangkahi": True,
                       "reason": "gerbang X dibuang khusus stonkfun"}
```

Penting: saat `need_x = False`, `self._xid` ikut kosong → cek X-ID (`g3b_x_id`)
otomatis lewat. Kalau sumber itu tetap butuh cek reuse X, panggil terpisah.

## 4. Saklar "wajib ada domain" — sediakan dua perilaku

Karena syarat domain == penghabisan buat stonkfun, bikin satu flag dan jelaskan
default-nya di banner boot:

| `sf_domain_wajib` | Perilaku |
|---|---|
| `False` (default) | domain dicek **kalau ada**: ≤10 hari & belum pernah dipakai CA lain |
| `True` | wajib punya website (seperti pump.fun) |

```python
if (getattr(self, "_sf", False) and not self._g("sf_domain_wajib", False)
        and not (v.domain or "")):
    got["g2_domain"] = {"ok": True, "dilewati": True,
                        "reason": "tanpa website — syarat domain dilewati"}
    r_d = {"ok": True, "seen_before": 0, "reason": "- tanpa website (stonkfun)"}
```

Log di banner biar operator tahu perilaku yang aktif:
`STONKFUN: gerbang X DIBUANG · domain<= 10h · belum pernah dipakai CA lain · ...`

## 5. Uji wajib sebelum restart (monkeypatch, nol jaringan)

Ganti `g1.check`, `g2.check`, `g3.check_domain`, `M.fetch_metadata`, `g4.check`,
`g5.check`, lalu panggil `GateRunner(None, cfg).vet(te)`. Kasus minimum:

| Kasus | Harapan |
|---|---|
| stonkfun, X 491 hari, website baru 5 hari | LOLOS, `g1` **tidak dipanggil** |
| stonkfun, tanpa website (default) | LOLOS (dilewati) |
| stonkfun, tanpa website, `sf_domain_wajib=True` | GUGUR |
| stonkfun, website 10 hari (pas batas) | LOLOS |
| stonkfun, website 12 hari | GUGUR `g2_domain` |
| stonkfun, domain dipakai CA lain | GUGUR `g3_domain_reuse` |
| pumpfun, X 491 hari | TETAP GUGUR `g1_x`, `g1` dipanggil |

**Jebakan skrip uji:** fake metadata harus mengisi kunci **`_web`** (bukan
`website`) — `domain_of()` membaca `meta["_web"]`. Salah kunci → `v.domain`
selalu kosong → kasus "12 hari" dan "domain dipakai" ikut LOLOS padahal harusnya
GUGUR (skrip uji bohong, bot-nya benar).

Indekser juga perlu stub kalau `ind=None`: `g3.check_uri` memanggil
`ind.peek_ref("uri", ...)` → `AttributeError: 'NoneType'`. Pakai stub dengan
`peek_ref → None` dan `__getattr__ → lambda`.

## 6. Bukti terverifikasi

| | sebelum | sesudah |
|---|---|---|
| stonkfun gugur di gerbang X | 27 dari 28 | **0** |
| stonkfun sampai antre beli (filter liq+naik) | 0 | **4 dari 6 masuk** |
| pump.fun | normal | normal (4 antre, 3 beli) |

Alasan gugur stonkfun pindah ke gerbang yang wajar: `g4_dev` (dev sudah deploy
2 koin), dan sisanya ditahan di antrean beli karena likuiditas < $1.000.

## 7. Memasang ulang gerbang GLOBAL tanpa mematikan pengecualian per-sumber

Saat operator minta gerbang global dinyalakan lagi ("akun X wajib ada, umur di bawah 20 hari, belum
pernah dipakai koin lain"), pengecualian lama untuk satu sumber (`sf_skip_x`) bisa **MATI SENYAP** —
tanpa error, tanpa log, hasilnya cuma berubah: koin stonkfun tanpa X gugur lagi seperti sebelum
dilonggarkan.

Mekanismenya: `_g1_dilangkahi` hanya melewati gerbang **UMUR**. Cek pemakaian-ulang tetap memanggil
`check_x(..., wajib=<flag global>)`, dan `wajib=True` menolak koin yang tidak punya X SAMA SEKALI.
Jadi begitu flag global dinyalakan, pengecualian itu tidak berguna lagi meski kodenya masih ada.

Aturannya: parameter `wajib` harus sadar-sumber.

```python
_wajib_x = bool(self._g("g1_wajib", False)) and not getattr(self, "_g1_dilangkahi", False)
r_x = g3.check_x(self.ind, v.x_handle, te.mint, wajib=_wajib_x)
```

Hasilnya: pump.fun = X wajib ada + umur ≤ N + belum pernah dipakai; stonkfun = X tidak wajib, tapi
kalau ada tetap dicek belum pernah dipakai. Sampaikan pembagian ini ke operator secara eksplisit dan
mintakan konfirmasi — dia yang memutuskan pengecualian itu masih dipakai atau tidak, dan perbedaan
perilaku antar sumber harus dia tahu, bukan dia temukan sendiri dari chat yang kosong.

**Angka ambang di dokumen ini cepat basi** (10 hari, 14 hari, 20 hari — berubah mengikuti permintaan
operator). Dokumen ini menyimpan POLA-nya; angka yang berlaku selalu dibaca dari config, jangan
disalin dari sini ke kode atau ke laporan.
