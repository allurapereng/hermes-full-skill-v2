# Peta pasar x402 & celah yang terbukti bisa dijual

Dipakai saat memilih APA yang dijual dan MEMBUKTIKAN ada uang di kelas itu, sebelum membangun endpoint.

## 1. Ekonomi pasar (cara mengukur, bukan angka hafalan)

Harga pasar hidup hampir seragam: **median $0,005/panggilan**, band nyata $0,001–$0,0085 untuk mayoritas listing.
Penghasilan = **panggilan × jumlah pembeli**. Contoh skala terukur dari papan direktori: satu penjual puncak
tercatat ~$45.000 dari ~5.944 pembeli; penjual lain ~$20.000 dari 569 pembeli; ~$10.000 dari 71 pembeli.
Artinya: **jumlah pembeli, bukan harga, yang menentukan** — naikkan harga malah mempersempit pasar.

Ambang keputusan: $100 pada $0,005 = 20.000 panggilan. Kalau kanal ini tidak realistis mencapai itu,
katakan terus terang bahwa ia kanal tambahan.

Pull angka segar (gratis, tanpa kunci) sebelum memutuskan produk:

```bash
curl -s 'https://settled.tools/v1/free/endpoints?status=live&sort=quality' | head -c 2000
curl -s 'https://settled.tools/v1/free/earners'                              # skala pemenang
curl -s 'https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources'  # katalog Bazaar (~51k endpoint)
```

Densitas per kategori (snapshot saat diukur): `ask` paling laku (puluhan ribu USD), `nlp` ~30 penjual,
`llm` ~27 penjual (top ~$8.500), sedangkan **`rpc`/`gas`/`ip`/`polymarket` hampir kosong penjual** —
kategori sepi = peluang pendatang, tapi pembelinya juga lebih sedikit. Kategori berpenjual padat biasanya
sudah menjual **data yang sama** (lihat celah #4).

## 2. Cara mengukur celah pasar (metode, bukan cerita)

1. Ambil katalog besar (Bazaar/`settled.tools`), lalu **stratifikasi: maksimum 3 endpoint per host** —
   tanpa itu satu host mendominasi sampel dan persentase jadi palsu.
2. Untuk tiap endpoint, tarik **dua sumber kebenaran**: (a) entri manifest/direktori (harga + `payTo` yang
   diiklankan), (b) challenge `402` hidup (harga + `payTo` yang benar-benar ditagih).
3. Hitung tiga selisih + liveness, lalu persentase → proyeksi ke ukuran katalog.
4. Endpoint yang menagih untuk **path ngawur** (gembok liberal) dihitung terpisah: ia menagih tanpa data.
5. Angka liveness/latensi dari direktori (`/v1/peek`, `/v1/free/check`) dipakai sebagai pembanding, bukan sumber utama.

## 3. Empat celah pasar yang terbukti berangka

Dari sampel ~1.900 endpoint / ~900 host (katalog 51k):

| celah | terukur | proyeksi katalog | cara membuktikan |
|---|---|---|---|
| **Harga manifest ≠ harga 402 hidup** | ~5% (93/1.878) | ~2.500 endpoint | satu pembayaran ber-tx: iklan $0,001, tagih $0,002 → tx + data diterima |
| **`payTo` manifest ≠ `payTo` tagihan** | ~1,6% (30/1.878) | ~800 | bandingkan alamat di manifest vs alamat di body `402` mentah |
| **Terdaftar live tapi mati** | ~1,5% (30/1.983) | ~770 | timeout/connection-refused/5xx, atau 404 tanpa redirect |
| **Listing tanpa bukti delivery** | ~89% (49/55) | — | bandingkan listing `payable` vs yang pernah `delivered` |

Ditambah **spread data identik**: satu vendor upstream (CoinGecko/DefiLlama/Wikipedia/postcodes) dijual oleh
puluhan–ratusan host berbeda dengan selisih harga sampai **ratusan sampai >10.000×**; ratusan klaster deskripsi
identik (≥5 penjual). Ini celah terbesar dan paling mudah dijelaskan ke pembeli.

## 4. Bentuk produk yang lahir dari celah itu

- **Buyer-Guard** — input satu URL endpoint, keluaran: liveness, delta harga manifest vs tagihan, `payTo`
  yang dipin (alarm bila bergeser), indikator ada/tidaknya bukti delivery, skor risiko. Menjawab ketakutan
  utama pembeli agen: "apakah saya ditagih lebih / dialihkan dananya / dibayar untuk data mati".
- **Price Router** — input kebutuhan data (kata kunci/domain/host), keluaran: endpoint **terverifikasi hidup**
  terurut termurah + penghematan vs termahal. Menangkap spread >10.000×.
- Keduanya boleh dibangun dari katalog yang sama yang kita pakai mencari celah: produk = hasil sampingan dari
  pengukuran yang sudah dilakukan.

## 5. Aturan biaya & kejujuran (jangan dilanggar)

- **Uji-bayar ke endpoint pihak lain = BIAYA**, catat di ledger biaya (bukan pendapatan). Bukti alur bayar cukup
  dari membayar endpoint sendiri, atau berhenti di challenge `402`.
- **Pendapatan hanya dihitung dari pengirim di luar daftar wallet sendiri.** Transfer dari wallet seller/uji kita
  = uang berpindah kantong; pernah membuat laporan "pembelian" palsu.
- Celah ini ditemukan dengan **membaca permukaan publik** (challenge 402, manifest) — tidak menyerang, tidak
  menguras dana siapa pun. Jangan pernah melakukan pembayaran besar hanya untuk membuktikan selisih harga;
  satu pembayaran termurah sudah cukup jadi bukti, sisanya diukur dari challenge.
