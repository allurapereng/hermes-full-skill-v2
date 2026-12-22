# Gerbang ANTI-RUG pump.fun — terverifikasi live (Okt 2026)

## Masalah yang dipecahkan

Bot sniper yang beli di detik 3-6 SETELAH event CreateV2 hampir selalu beli di PUNCAK.
Bukti: 12 koin lolos gerbang umur/reuse/dev/audit → 11 posisi ditutup, mayoritas
-20% s/d -64%. Koin yang benar-benar naik hampir tidak ada.

Sebab: di detik 3-6 kita bukan pembeli pertama — kita pembeli KEDUA/BELAKANGAN.
Sniper bot dan dev sudah masuk lebih dulu; beli kita yang mengangkat harga mereka,
lalu mereka jual ke kita (kita jadi likuiditas keluar).

## Data pembeda (diambil dari Jupiter + kurva on-chain)

| Koin | SOL masuk kurva | holder | beli/jual | hasil |
|------|-----------------|--------|-----------|-------|
| sehat (lolos) | 6,1 | 12 | 3,14x | lanjut naik |
| mati | 0,00 | 1 | - | never move |
| mati | 0,00 | 5 | - | never move |
| dump | 7,0 | - | - | -11,5% dalam 8 detik |
| telat | 29,6 (3,9x harga awal) | 14 | - | sudah di puncak |

**Tanda paling kuat = NEGATIF.** `terangkat_sol` negatif (contoh -6,7 / -29,6) artinya
virtualSolReserves turun DI BAWAH 30 SOL awal = orang sudah JUAL BALIK ke kurva.
Tidak ada satupun koin dengan nilai negatif yang layak dibeli.

## Struktur akun bonding curve pump.fun (untuk dekode)

Program: `6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P`
PDA: `find_program_address([b"bonding-curve", mint], PUMP)`

Layout setelah 8 byte discriminator (little-endian):
```
u64 virtualTokenReserves   # awal 1_073_000_000_000_000
u64 virtualSolReserves     # awal 30_000_000_000 (30 SOL)
u64 realTokenReserves
u64 realSolReserves
u64 tokenTotalSupply
bool complete
```

Turunan:
```python
harga           = v_sol / v_token                 # SOL per token mentah
terangkat_sol   = (v_sol - 30e9) / 1e9            # NEGATIF = kurva sudah dikuras
tejual_pct      = (1.073e15 - v_token) / 1.073e15 * 100
lonjakan        = harga / (30e9 / 1.073e15)       # berapa x dari harga awal
```

Baca WAJIB `commitment: "processed"` — token baru belum finalized, hasilnya null.

## Saringan (R1-R6)

Semua di `sniper/gates/antirug.py`, dipanggil HANYA setelah gerbang dasar lolos
(mahal: ~8 detik untuk cek momentum).

| # | Saringan | Ambang default | Sumber |
|---|----------|----------------|--------|
| R1 | lonjakan harga | <= 3,0x harga awal | kurva on-chain |
| R2 | SOL masuk kurva | >= 1,5 SOL | kurva on-chain |
| R3 | momentum @t+8s | >= -8% | kurva on-chain |
| R4 | jumlah pemegang | >= 6 | Jupiter tokens/v2 |
| R5 | konsentrasi top-10 | <= 30% | Jupiter tokens/v2 |
| R6 | tekanan beli/jual | >= 0,90x | Jupiter stats5m |

R1-R3 SELALU tersedia (1 panggilan RPC). R4-R6 opsional — kalau Jupiter belum
mengindeks koin, TIDAK memblokir tapi dicatat sebagai "belum terverifikasi".
Kurva TIDAK terbaca = TOLAK (fail-closed).

## Konsekuensi yang harus diterima

Entri bergeser dari detik 3-6 → detik ~15-18. Kehilangan posisi "paling awal",
dapat gantinya: buang koin mati-on-arrival. Ini pertukaran yang benar kalau
win-rate tanpa filter < 20%.

## Endpoint Jupiter yang dipakai

`GET https://lite-api.jup.ag/tokens/v2/search?query=<mint>` (fallback api.jup.ag)

Field berguna: `holderCount`, `audit.topHoldersPercentage`,
`audit.mintAuthorityDisabled`, `audit.freezeAuthorityDisabled`, `organicScore`,
`isVerified`, `mcap`, `stats5m.{priceChange,buyVolume,sellVolume,numBuys,numSells}`,
`stats1h.{priceChange,volume}`.

CATATAN: field ini TIDAK ada di host `/swap/v1` — path-nya `tokens/v2/search`.
Panggilan lewat helper `_jup_get` yang berprefiks `/swap/v1` akan 404.

## Tampilan panel

Dua tombol: "✅ Lolos Scan" (koin yang lolos SEMUA gerbang termasuk anti-rug,
dengan baris data anti-rug) dan "❌ Digugurkan anti-rug" (yang dibuang, beserta
alasannya) — supaya bisa dibandingkan dan ambangnya disetel ulang.
Data disimpan di `data/lolos.json` + `data/gugur.json` (tulis atomic tmp+rename).
