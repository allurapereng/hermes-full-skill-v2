# Matematika SeedScope — dan di mana modelnya gagal

Dokumen ini catatan rumus yang dipakai `scripts/seedscope.py`. Semua angka bisa dihitung ulang.

## 1. Entropi → frasa (BIP39)

```
b = E ‖ SHA256(E)[0:4],  E ∈ {0,1}^128
i_j = b[11(j−1) : 11j],  frasa = W[i_1] … W[i_12]
|V| = 2048^12 / 16 = 2^128
```

Checksum 4 bit = filter termurah: 15 dari 16 kandidat acak gugur sebelum PBKDF2. Itu sebabnya urutan biaya harus `SHA256 → bloom → PBKDF2 → EC`.

## 2. Frasa → seed → master (BIP39/BIP32)

```
S  = PBKDF2-HMAC-SHA512(NFKD(frasa), "mnemonic" ‖ p, 2048, 64)
(k0, c0) = HMAC-SHA512("Bitcoin seed", S)
I  = HMAC-SHA512(c_p, 0x00 ‖ ser256(k_p) ‖ ser32(i))      # hardened
I  = HMAC-SHA512(c_p, serP(K_p) ‖ ser32(i))                # normal
k_i = (I_L + k_p) mod n
A   = B58Check(0x00 ‖ HASH160(serP(K)))
```

`n = FFFFFFFF FFFFFFFF FFFFFFFF FFFFFFFE BAAEDCE6 AF48A03B BFD25E8C D0364141`.

## 3. Peluang pencarian (dan mengapa ia bukan jalan)

```
P(hit) = 1 − exp(−r·m·K·t / |E|)
E[t]   = |E| / (r·m·K)
```

Dengan `r = 10^6` seed/detik, `m = 80` alamat/seed, `|E| = 2^128`:
`E[t] ≈ 4×10^30 detik ≈ 1,3×10^23 tahun`. Menambah GPU hanya mengalikan `r` secara linear; satu-satunya pengungkit adalah `K` (jumlah wallet berisi dana) atau `|E|` yang cacat — dan keduanya bukan milik orang lain untuk diakses.

## 4. Nonce reuse (ECDSA)

```
s = k^(−1)(z + r·d) mod n
k = (z1 − z2)/(s1 − s2) mod n
d = (s1·k − z1)/r mod n
```

Ambiguitas yang wajib ditangani: normalisasi low-S (`s > n/2 → s ← n−s, z ← n−z`), dan `(r, n−r)`. Praktiknya: coba 4 kombinasi flip, verifikasi `k·G` dan `d·G == pubkey`. Schnorr/BIP340 kebal karena nonce deterministik per key+msg.

Biaya per grup: 2 titik EC — sekitar 10^5× lebih murah per hasil dibanding enumerasi seed.

## 5. Taproot key-path (BIP341/86)

```
t = H_TapTweak(x(P)),  Q = P + t·G,  x(Q) 32 byte
H_Tag(tag, m) = SHA256(SHA256(tag) ‖ SHA256(tag) ‖ m)
```

`P` wajib ber-`y` genap. Script-tree tweak butuh merkle root; tanpa itu jangan diklaim cocok.

## 6. Bloom filter (untuk audit dataset milik sendiri)

```
ε ≈ (1 − e^(−k·n/m_b))^k,   k_opt = (m_b/n)·ln2
```

`ε = 1%` → 9,6 bit/elemen; `n = 50 juta` → 60 MB, `k = 7`. `ε = 0,1%` → ~90 MB. Filter hanya penyaring; verifikasi akhir selalu ke node/berkas sendiri.

## 7. Di mana hasil dokumen ini tidak berlaku

- `2^128` tidak bisa ditembus; semua klaim “GPU 10× lebih cepat” tidak mengubah orde besaran.
- Frasa contoh dokumentasi sudah lama disapu; nilainya latihan, bukan pendapatan.
- Electrum 1.x memakai stretch 100k SHA256 (≈24× biaya BIP39) dan wordlist 1626 kata tanpa checksum — model BIP39 di atas tidak mewakilinya.
- Taproot dengan script tree tidak bisa dicocokkan dari x-only key saja.

## 8. Electrum 1.x (audit wallet lama milik sendiri)

```
stretch(seed): x = seed; ulangi 100_000×: x = SHA256(x ‖ seed)
indeks: n; 12×: kata = OLD_WORDS[n mod 1626]; n //= 1626
path: m/0/i (terima), m/1/i (kembalian), gap 5
```
Stretch 100k kompresi ≈ 24× biaya PBKDF2 BIP39, dan tanpa checksum → tidak ada filter murah. Wordlist 1626 kata, urutan jangan diubah.

## 9. Generator lemah (untuk memeriksa seed buatan aplikasi sendiri)

Java `java.util.Random` = LCG 48-bit, bukan MT:
```
seed = (seed ^ 0x5DEECE66D) & (2^48 − 1)
next31(): seed = (seed·0x5DEECE66D + 0xB) & (2^48 − 1); return seed >>> 17
nextInt(2048) = next31() >>> 20      nextInt(256) = next31() >>> 23
```
MT19937: `mt[0]=seed; mt[i]=1812433253·(mt[i−1]^(mt[i−1]>>30))+i`; twist + temper standar.
Ruang seed berbasis waktu: detik 2010–2026 ≈ 5,05×10^8; milidetik ≈ 5,05×10^11 (≈58 hari pada 10^5/dtk/GPU).
Yang tidak enumerable: `new Random()` modern (nanoTime ^ seedUniquifier).

## 10. xpub bocor

`xpub` memberi semua alamat anak non-hardened tanpa `k_p`: 2^31 alamat per akun. Jadi bila xpub proyek sendiri pernah terbit, anggap seluruh cabang alamat publik — periksa riwayat penerimaan dana ke cabang itu.

## 11. Penjumlahan skalar modulo n — vektor wajib

```
R = a + b (256-bit, carry dihitung)
S = R - n
pakai S bila carry==1 atau borrow==0, selain itu R
```
Vektor penentu (little/big-endian apa pun, nilainya sama):

| # | a | b | hasil |
|---|---|---|---|
| 3 | n−1 | 1 | 0 |
| 5 | n−1 | n−1 | n−2 |
| 8 | FF…FF | 0 | 0x1000003D1 (2^256 mod n) |
| 9 | FF…FF | 1 | 0x1000003D2 |

Bila #8/#9 tidak persis, carry hilang → semua kunci turunan meleset tanpa gejala.

## 12. MT19937 known-answer test

```
init_genrand(5489) → 3499211612, 581869302, 3617621864, …
```
Dua angka pertama dijadikan jangkar: init atau tempering salah → semua varian pengambilan indeks ikut salah.

## 13. Biaya passphrase

Salt menjadi `"mnemonic" ‖ p`, sehingga setiap entri kamus mengulang SELURUH kelas. Batas praktis: `|P| ≤ 10^4`, dan hanya untuk kelas sempit (≤30 hari). Aturan berhenti berbasis data: hit rate < 1e−6 setelah ≥1 juta kandidat → hentikan passphrase untuk mode itu.

## 14. Ruang varian unik (V4)

```
|V4| = 2048·2047·…·2037 = 2048! / 2036!
rasio terhadap 2048^12 ≈ 0,9366  (ruang menyusut 6,4%)
```
V4 adalah kelas berbeda, bukan varian kecil: distribusinya lain, jadi tidak boleh dicampur dengan V1–V3 saat menghitung peluang.

## 15. Yang tidak dimuat alat ini

- Kernel GPU untuk menyapu rentang timestamp siapa pun.
- Dump UTXO mainnet + bloom + penyapu dana.
- Pencarian frasa wallet milik orang lain.

Alasannya teknis dan bisa dihitung: `P = 1 − exp(−r·m·K·t/|E|)`; menaikkan `r`/`m` hanya linear, dan `K` bukan milik kita untuk diakses. Alat ini hanya memeriksa seed yang pemiliknya sudah memegang frasanya.

## 16. bech32 / bech32m (Encoding alamat)

```
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
GEN     = [0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3]
polymod: chk=1; b=chk>>25; chk=((chk&0x1ffffff)<<5)^v; xor GEN[i] untuk bit b
expand(hrp) = [ord(x)>>5 …] + [0] + [ord(x)&31 …]
checksum   = polymod(expand(hrp)‖data‖[0]*6) ^ const
const: bech32 = 1, bech32m = 0x2bc830a3
```
Aturan: witness v0 WAJIB bech32; v1–v16 WAJIB bech32m; huruf besar/kecil tidak boleh campur; panjang ≤90; program 2–40 byte.

Vektor jangkar (BIP86, key-path):
```
x-only a60869f0dbcf1dc659c9cecbaf8050135ea9e8cdc487053f1dc6880949dc684c
→ bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr
```
Negatif: `bc1qw508…v8f3t5` (v0 dengan bech32m) dan `…kedrcR` (huruf campur) harus DITOLAK.

## 17. TapTweak (key-path)

```
t = H_TapTweak(x(P))  dengan P ber-y genap (jika ganjil: k ← n−k, P dihitung ulang)
Q = P + t·G
alamat = bech32m(hrp, 1, x(Q))
```
Kesalahan paling umum: menegasikan `k` tetapi memakai `P` lama → alamat meleset tanpa gejala. Uji jangkar BIP86 di atas wajib lulus.

## 18. WIF

```
WIF = B58Check(0x80 ‖ priv32 ‖ 0x01)   # compressed mainnet
```
Dipakai untuk verifikasi baris laporan; nilai penuh tidak pernah ditulis ke log publik.

## 19. Skema status laporan audit (tanpa penyapuan)

```
EMPTY · DUST · ELIGIBLE · SIGNED · ACCEPTED · CONFIRMED · FINAL · STUCK · LOST · ABANDONED · FAILED · ENCODE_BUG
```
Alat ini berhenti di `EMPTY/DUST/ELIGIBLE` dan hanya melaporkan; tidak membangun tx, tidak menyapu.
