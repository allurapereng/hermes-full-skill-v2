# 3. Ambang yang dipakai (dan alasannya)

## 3. Ambang yang dipakai (dan alasannya)

- **mintAuthority aktif** → risiko utama; siapa pun yang memegangnya bisa mencetak suplai tanpa batas lalu menjualnya.
- **freezeAuthority aktif** → risiko pemblokiran penjualan per akun.
- **Token-2022 + `permanentDelegate`** → dev bisa menarik token dari dompet holder; **`transferHook`** bisa memblokir transfer; **`transferFee`** memotong tiap jual/beli.
- **top1 ≥ 60% suplai** → praktis satu dompet menguasai pasar; **≥ 25%** sudah patut dicatat. **top10 ≥ 90%** → catat.

**Cara membaca konsentrasi dengan jujur:** `getTokenLargestAccounts` dibanding **suplai mint**, bukan suplai beredar. Koin yang likuiditasnya masih di pool bisa tampak "top10 100%" padahal sebagian besar ada di pool/LP. Karena itu ambang di atas dipakai sebagai **petunjuk + catatan**, dan hanya disebut RISIKO saat angkanya ekstrem. Jangan melaporkan "dikuasai 1 dompet" tanpa menyebut angka dan basisnya (suplai mint).

### Dipakai sebagai gerbang eksekusi, bukan hanya laporan

Hasil `deep()` dipakai sebagai **syarat sebelum menembak/membeli**, bukan sekadar bahan laporan. Tolak eksekusi bila
`mintAuthority` atau `freezeAuthority` masih aktif, `top1 ≥ 60%` suplai, atau `top10 ≥ 95%`. **Kalau hasil deep scan
untuk mint itu belum ada, jangan eksekusi** — tunggu putaran pemeliharaan mengisinya; "tidak bisa dipastikan" sama
dengan "jangan beli". Gerbang ini menangkap koin yang lolos SEMUA syarat panel (grafik SEHAT, skor 80, audit tinggi)
tetapi dikuasai satu dompet. Sediakan ambangnya sebagai setelan (`pil_onchain`, `pil_onchain_top1`, `pil_onchain_top10`)
supaya bisa dilonggarkan operator tanpa menyentuh kode, dan tulis alasan penolakan apa adanya di log
(`on-chain: top1 99% (>= 60%, dikuasai 1 dompet)`).

### Gerbang mutu hulu (saringan sebelum koin masuk daftar pantau)

Panel yang menyaring koin untuk operator menerbitkan **mutu per koin + alasan tolak**, bukan hanya daftar yang lolos:

- Syarat keras (semua wajib): audit lulus ≥7 · top10 ≤60% · dev ≤10% · pajak ≤500 bps · likuiditas ≥$8.000 ATAU
  bonding ≥80% · holders ≥25 · momentum bergerak ke atas (status NAIK dengan Δ>0).
- Skor 0–100 berbobot: audit 25 · likuiditas 20 · bonding 15 · holder/konsentrasi 15 · dev+lp+pajak 15 · momentum 10.
- Per koin terbitkan `kualitas`, `lolos`, `kualitas_alasan[]`; di ringkas terbitkan jumlah lolos, jumlah "hampir"
  (gagal tepat satu syarat), dan median mutu.
- **Panel kosong wajib bisa dibuktikan sebagai akibat aturan, bukan kerusakan.** Tampilkan hitungannya
  (`lolos n · hampir m · mutu median x` + jumlah koin yang diperiksa) supaya nol bisa diaudit operator tanpa membuka kode.
- Momentum sebagai syarat keras berarti pasar datar menghasilkan nol koin lolos — itu perilaku benar. Jangan melonggarkan
  ambang demi mengisi panel, apalagi mengorbankan syarat keamanan (authority aktif, konsentrasi ekstrem) untuk momentum.
- Momentum tidak membatalkan keamanan: koin naik berlipat tapi dev memegang mayoritas atau holders segelintir tetap DITOLAK,
  dan itu disampaikan apa adanya ke operator.

