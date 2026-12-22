---
name: belijual-panel
description: "Ubah panel /belijual: gerbang v3 dan ujinya."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [solana, panel, gates, test, pm2]
triggers: ["/belijual", "panel belijual", "gerbang v3", "uji_v3"]
dependencies: [python3, pm2, flask-or-similar, solana-rpc, dexscreener-api]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal, browser]
---

# Panel /belijual (Solana beli/menunggu) — gerbang v3 + uji

## When to use

- Mengubah mesin gerbang `/belijual` (ambang, status NAIK, urutan koin) atau `v3.py`.
- Panel menampilkan kosong / salah klasifikasi dan perlu dibedakan dari panel rusak.
- Menambah field dari `/analisa` ke `/belijual` dan memverifikasi render UI.
- Operator minta rollback ke versi panel sebelumnya.

Bukan untuk: scanner Solana umum (`solana-newcoin-scanner`), eksekusi swap (`memecoin-launch-sniper`), atau cek keamanan token satu koin (`solana-token-safety-check`).

## Langkah kerja

1. Backup: `cp server.py server.py.bak-<tag>` (+ `web/index.html`).
2. Ubah `v3.py`, jalankan `python3 uji_v3.py` (asersi keras: siklus 1 tunggu, siklus 2 beli, gerbang gagal menggagalkan, jitter 1 siklus ditoleransi, BAHAYA tidak lolos). Untuk perubahan ambang: uji inline lewat `putuskan` dengan dict sintetis — sertakan NILAI AMBANG PERSIS plus satu di atas dan satu di bawah.
3. `pm2 restart belijual`, curl `/belijual/api/data`: cek `versi:v3`, semua koin punya `gerbang`, tidak ada kelas beli tanpa konfirmasi ≥2.
4. Konfirmasi butuh 2 siklus à 20 dtk — `sleep 45` lalu curl lagi untuk bukti akumulasi. Bucket siklus hanya diubah di pemanggil memo (`server.py`); `v3.catat()` netral siklus.
5. Periksa UI: grid `v3gerbang` di `web/index.html` merender `k.gerbang` (✓/✗ + nama + ket) di bawah strip; daftar alasan ❌/✅ lama disembunyikan (`display:none`) — jangan tampilkan dua-duanya.
6. Setelah restart, curl `/api/data` bisa balik kosong karena cache hangat ±30 dtk; beri `sleep 20–30` sebelum menyimpulkan crash.

## Gerbang keamanan yang tidak boleh dilonggarkan

Gerbang aman mengalahkan momentum. Untuk tiap koin, yang wajib dicek (butuh mint address saja, tanpa connect wallet):

| Cek | Kenapa |
|---|---|
| mint authority dicabut | kalau masih ada, dev bisa cetak suplai baru |
| freeze authority dicabut | kalau masih ada, akun holder bisa dibekukan → honeypot |
| likuiditas burned/locked | LP di wallet tim = risiko rug pull |
| konsentrasi holder (top1/top10) | beberapa wallet memegang mayoritas = distribusi palsu |
| ekstensi Token-2022 (`transferFee`, `transferHook`, `permanentDelegate`) | fee ekstrem / hook bisa memblokir jual |

- "NAIK ≠ layak beli": koin naik 4× dengan dev memegang 74% atau holders 3 tetap masuk daftar pantau tapi DITOLAK. Jangan melonggarkan gerbang keras demi mengisi panel saat pasar lesu.
- Sumber harga/nama cadangan: Dexscreener API publik (`api.dexscreener.com`, endpoint token/pairs; profil dibatasi 60 req/menit) — cache per mint, jangan panggil per request panel.
- **Batas DexScreener yang menentukan desain cache** (dokumentasi referensi): endpoint `pairs`/`token-pairs` **300 req/menit**, endpoint profil/boost/ads **60 req/menit**. `GET /latest/dex/tokens/{addresses}` menerima **hingga 30 alamat dipisah koma** dalam satu panggilan — kelompokkan mint per 30, jangan satu request per koin. Field yang sudah ada: `priceUsd`, `fdv`, `marketCap`, `liquidity` (objek), `pairCreatedAt`, `dexId`.
- Cek saldo SPL jangan pakai `uiAmount` (deprecated): `getTokenAccountBalance` mengembalikan `amount` (string integer mentah), `decimals`, dan `uiAmountString`. Hitung sendiri `Decimal(amount)/10**decimals` agar tidak kena pembulatan float.

## Pitfall API panel (rantai /analisa ⇄ /belijual)

- **Filter yang membuang item WAJIB mempublikasikan yang dibuang.** Mode "naik-saja" yang `continue` tanpa jejak membuat panel tampak kosong saat pasar merah dan tak bisa dibedakan dari panel rusak. Publikasikan kunci `tersembunyi` (nama, status, Δ mcap) + `?mode=semua`, dan tampilkan jumlahnya di UI ("disembunyikan (bukan naik): N koin").
- **Saklar mode hidup sebagai PARAMETER fungsi, bukan variabel modul global.** Auto-refresh menimpa global kembali ke bawaan. Pola benar: `_hitung(mode_naik: bool | None = None)` → `None` = setelan bawaan.
- **Jangan memakai `parse_qs` tanpa impor** (gejala: `NameError` mematikan endpoint); parsing manual `bag.startswith("mode=")` cukup.
- **Satu kunci data untuk semua konsumen hilir.** Hulu yang mengisi `rincian` tetapi `koin` kosong membuat panel hilir membaca nol; samakan kunci (`koin` = `rincian` bila kosong) dan ambang umur.
- **Koin NAIK dari `/analisa` wajib ikut pantauan hilir DAN diprioritaskan.** Bawa `kualitas`, `lolos_mutu`, `kualitas_alasan`, tandai `dari_analisa_naik = (status == "NAIK")`; urutan: lolos gerbang → NAIK → skor menurun.
- **Tandai NAIK di UI, bukan hanya di data.** Badge + `mutu N` per kartu, verifikasi lewat DOM (`document.body.innerText`), cocokkan jumlah badge dengan `ringkas.naik_hulu_n`.
- **Sisipkan field lewat NOMOR BARIS**, bukan replace pola multi-baris (f-string panjang diam-diam tidak cocok). Cari baris penanda, sisipkan, `grep -n`, `ast.parse` sebelum restart.

## Contoh

```bash
cp server.py server.py.bak-$(date +%s)
python3 uji_v3.py && pm2 restart belijual && sleep 25
curl -s localhost:8080/belijual/api/data | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('versi'),len(d.get('koin',[])),d.get('ringkas'))"
```

## Edge case

- Respons kosong tepat setelah restart = warmup cache; cek `pm2 list` + log error sebelum menyebut crash.
- Semua koin NAIK tapi `hidden` kosong → periksa penulisan `tersembunyi` di dalam loop yang sama.
- Endpoint lambat karena N panggilan Dexscreener per koin → cache wajib; kalau tidak, panel timeout saat pasar ramai.
- Koin delisted di Dexscreener → nama fallback ke DB scanner (`/root/solscan/data/solscan.db`), jangan tampil CA saja.

## Guardrail

- Jangan melonggarkan threshold keras (mint/freeze/LP/holder) — kalau data untuk satu cek tidak tersedia, tandai "tidak diketahui", bukan lolos.
- Jangan menampilkan dua daftar alasan (lama + baru) sekaligus; satu sumber kebenaran.
- Jangan mengubah `v3.py` tanpa backup dan uji.
- Sebutkan kepada operator koin yang disembunyikan, bukan menyembunyikannya diam-diam.

## Kriteria selesai

- [ ] `uji_v3.py` lulus (termasuk kasus ambang tepat di batas), backup tersimpan.
- [ ] `curl /belijual/api/data` menunjukkan `versi`, `gerbang` di semua koin, konfirmasi ≥2, dan `tersembunyi` terisi saat pasar merah.
- [ ] UI terverifikasi via DOM: badge NAIK/mutu tampil dan jumlahnya cocok dengan `ringkas`.
- [ ] Respons kosong pasca-restart dijelaskan sebagai warmup atau error log dikutip.

## Sumber

- `https://docs.dexscreener.com/api/reference` — batas 300 req/menit (pairs) vs 60 (profiles), `tokenAddresses` ≤30, field `priceUsd/fdv/marketCap/liquidity/pairCreatedAt`.
- `https://solana.com/docs/rpc/http/gettokenaccountbalance` — `amount` mentah, `decimals`, `uiAmountString`, `uiAmount` deprecated.
- `https://solana.com/developers/cookbook/tokens/get-token-balance.md` — resep saldo SPL yang direkomendasikan.
