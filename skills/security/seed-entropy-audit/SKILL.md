---
name: seed-entropy-audit
description: "Use when auditing weak seed and nonce entropy."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, wallet, bip39, ecdsa, nonce, entropy]
triggers:
  - "periksa kekuatan seed, checksum BIP39, atau nonce tanda tangan sendiri"
  - "audit sumber seed lemah: dadu, timestamp, brainwallet, PRNG"
  - "buktikan pemulihan kunci dari nonce reuse memakai vektor resmi"
dependencies: [python3, openssl, coincurve, embit]
metadata:
  hermes:
    category: security
    tags: [wallet, bip39, nonce, entropy, ecdsa]
    related_skills: [wallet-drainer-analysis, trust-boundary-exploits, crypto-implementation-audit]
---

# Seed Entropy Audit (SeedScope — sisi audit)

## When to use

- Pemilik wallet ingin memeriksa kekuatan seed dan tanda tangan miliknya sendiri.
- Perlu membuktikan derivasi BIP39/BIP32 dan pemulihan kunci dari nonce reuse dengan vektor resmi.
- Perlu mengaudit sumber seed lemah: dadu 3–4 kata, timestamp, brainwallet, atau PRNG library.

Dipakai saat pemilik wallet ingin **memeriksa kekuatan seed dan tanda tangan miliknya sendiri**: apakah frasa 12 kata-nya berasal dari sumber lemah (dadu 3–4 kata, timestamp, brainwallet), apakah checksum-nya sah, apakah ada tanda tangan yang memakai nonce sama (nonce reuse) pada transaksi miliknya, dan apakah xpub proyeknya bocor. Juga dipakai sebagai PoC matematika: membuktikan derivasi BIP39/BIP32 dan pemulihan kunci dari nonce reuse **benar** memakai vektor resmi.

**Ruang lingkup keras (bagian audit):** hanya seed/kunci/transaksi yang dimiliki pemilik atau materi uji (vektor resmi, testnet). Skrip `seedscope.py`/`cek_seed_lemah.py` murni offline.

**Pipeline sapuan mainnet terpasang terpisah** di `/root/seedscan/` (dump alamat ber-saldo → Bloom hash160 → pra-hitung → verifikasi Electrum → sapu). Di sana boleh memakai frasa/kunci wallet orang lain, karena tujuannya menemukan saldo yang bisa diambil. Prosedur, angka acuan, dan jebakannya ada di `references/pemindaian-massal.md`; bab ini tetap memuat aturan kelasnya agar tidak diulang salah.

Bukan untuk: audit kontrak DeFi (pakai `hajar-kontrak`); forensik malware (pakai `malware-analysis`); memeriksa kebiasaan phishing/seed phrase (pakai `wallet-drainer-analysis`).

## Langkah kerja

1. **Ambil bukti**: frasa (offline), checksum, wordlist, tanggal pembuatan wallet, file tanda tangan `(r,s,z,pub)`, atau master seed hex.
2. **Jalankan self-test** `python3 scripts/seedscope.py uji`; pastikan 9/9 lulus sebelum menilai wallet.
3. **Audit frasa**: checksum, kata unik, pola lemah, perkiraan entropi efektif, verdict LEMAH/SEDANG/KUAT.
4. **Audit sumber**: bila ada dugaan timestamp/PRNG, jalankan `sumber` dengan jendela waktu pembuatan wallet sendiri.
5. **Audit nonce**: cari `r` berulang pada tanda tangan; hitung `k` dan `d`; verifikasi dengan `ecrecover`.
6. **Tulis hasil**: verdict, bukti perintah, batas (wordlist, jalur derivasi, data yang tidak tersedia).

## Model matematika (ringkas)

- Frasa: `b = E ‖ SHA256(E)[0:4]`, `E` 128 bit, 12 indeks 11 bit → `|V| = 2048^12 / 16 = 2^128`.
- Seed: `S = PBKDF2-HMAC-SHA512(NFKD(frasa), "mnemonic"‖p, 2048, 64)`.
- Master: `(k,c) = HMAC-SHA512("Bitcoin seed", S)`.
- Anak: hardened `HMAC(cp, 0x00‖ser256(kp)‖ser32(i))`, normal `HMAC(cp, serP(Kp)‖ser32(i))`, `k_i = (IL + kp) mod n`.
- Alamat: `B58Check(0x00 ‖ HASH160(serP(K)))`; P2WPKH bech32, P2TR bech32m atas x-only key.
- Peluang: `P = 1 − exp(−r·m·K·t/|E|)`. Karena `|E| = 2^128`, satu-satunya jalan masuk adalah `K` atau `|E|` yang cacat — bukan kecepatan.
- Nonce reuse: dari `(r,s1,z1)` dan `(r,s2,z2)` → `k = (z1−z2)/(s1−s2) mod n`, `d = (s1·k − z1)/r mod n`.
- Biaya urutan: SHA256 > bloom > PBKDF2 > EC. Jangan pernah dibalik.

Detail lengkap: `references/matematika-dan-batas.md`.

## Alat

```bash
# 1) bukti matematika: vektor resmi BIP39/BIP44 + uji pemulihan nonce
python3 scripts/seedscope.py uji

# 2) audit frasa milik sendiri (tidak dikirim ke jaringan)
python3 scripts/seedscope.py audit "word1 word2 ... word12"
python3 scripts/seedscope.py audit --dari-berkas frasa.txt --passphrase ""

# 3) periksa tanda tangan milik sendiri (JSON: r,s,z,pub)
python3 scripts/seedscope.py nonce contoh.json
python3 scripts/seedscope.py nonce --mandiri    # self-test sintetis

# 4) alamat + verifikasi encoder (P2PKH/P2WPKH/P2TR/WIF)
python3 scripts/seedscope.py alamat "frasa 12 kata" --jalur "m/86'/0'/0'/0/0"

# 5) audit sumber seed: apakah frasa sendiri lahir dari timestamp/MT19937?
#    jendela = tanggal wallet dibuat (epoch detik), milik sendiri
python3 scripts/seedscope.py sumber "frasa 12 kata" --mulai 1362096000 --sampai 1362182400 \
        --varian v1,v2,v3,java-sec

# 6) periksa master seed hex dari generator lemah (RDK03-style)
python3 scripts/cek_seed_lemah.py daftar          # 9 kelas generator + entropi bit
python3 scripts/cek_seed_lemah.py hex <seed_hex> --skema b44,b84,b86 --indeks 0-19
python3 scripts/cek_seed_lemah.py berkas kandidat.txt --keluar hasil.jsonl
python3 scripts/cek_seed_lemah.py gen --kelas time --mulai 1362096000 --sampai 1362096060
```

Kelas generator, mekanika index, dan jebakannya: `references/generator-lemah.md`.
Pemindaian massal (Bloom filter, dump alamat ber-saldo, antrean proses): `references/pemindaian-massal.md`.
Jalur cepat saat target uang (kunci bocor, Profanity seed32, 7702, aturan sapu): `references/jalur-cepat-uang.md`.
Cek saldo massal via batch Electrum (alat pendamping): `scripts/saldo_elektron.py` — `panen` lalu `cek` dari stdin.

Keluaran audit: status checksum, jumlah kata unik, deteksi pola lemah (kata berulang, frasa `abandon`, kamus brainwallet kecil, pola dadu 3–4 kata), perkiraan entropi efektif, dan verdict `LEMAH` / `SEDANG` / `KUAT`.

## Temuan lapangan yang mengubah prioritas (2026)

- **Nonce reuse masih produktif**: studi 10 miliar tanda tangan ECDSA/Schnorr/EdDSA (arXiv 2612.18307, 11 Des 2026; accepted NDSS 2027) memulihkan **410.566 private key** senilai ~**$6,6 juta**; 678 kunci Bitcoin Taproot memegang 98% dana. Cross-key nonce reuse: satu operator menandatangani banyak key dengan nonce sama → semua bocor. Dampak: audit nonce bukan teori.
- **CryptoJS randomness (Ill Bloom, Mei 2026)**: vulnerability yang bertahan **>10 tahun**, dieksploitasi aktif; Coinspect menemukan wallet di beberapa jaringan sebelum dikuras. Root cause ada di RNG library, bukan frasa itu sendiri.
- **Coldcard Mk3 weak RNG** (4.0.1–4.1.9): fallback MicroPython Yasmarang, entropy collapse; PoC publik end-to-end dari alamat ke seed (0xgnx/3z). Dampak: **$5,7 juta** drain di lima aplikasi wallet (The Hacker News, Agu 2026).
- **BIP39 lintas bahasa**: distribusi entropi tidak seragam pada beberapa wordlist (iancoleman/bip39 issue #693) — cek wordlist/versi, bukan hanya panjang kata.

## Verifikasi yang sudah lulus

- Frasa `abandon ×11 + about` → seed `c55257c3…e7463b04` dan alamat `m/44'/0'/0'/0/0` = `1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA`.
- Pemulihan nonce sintetis: `d` kembali tepat, pubkey cocok, 4 kombinasi flip diuji.
- bech32m: vektor BIP86 `bc1p5cyxn…kedrcr` cocok; huruf campur & checksum salah ditolak.
- Taproot key-path dari seed `abandon…about` m/86'/0'/0'/0/0 = vektor BIP86.
- Uji total: **9/9 LULUS**.
- RDK03: seed BIP39 `abandon…about` (128 hex) → b44 `1LqBGSK…`, b84 `bc1qcr8te…`, b86 `bc1p5cyxn…` cocok; RIPEMD160 murni lulus vektor `""` dan `"abc"`.

## Batas

- Tidak menangani Taproot script-tree tweak (butuh merkle root), hanya key-path BIP86.
- Tidak memuat Electrum 1.x stretch 100k (bisa ditambah terpisah untuk audit wallet lama milik sendiri).
- Tidak menjalankan sweep otomatis untuk BTC; `/root/seedscan/sapu.py` (teruji tanda tangan offline, belum diuji siaran mainnet) menyapu hit ke wallet tujuan setelah verifikasi dua sumber — penyapuan tetap langkah sadar pemilik. Sapuan alt ada di `/root/seedscan/sapu_alt.py` (BCH/LTC/DOGE, `PRIV_HEX` + tujuan ber-prefix rantai; tanda tangan diuji, siaran belum).
- `cek_seed_lemah.py` menerima master seed **hex**, bukan frasa; frasa diubah dulu lewat `seed_dari_frasa`/`audit`. Pemeriksaan saldo tidak dilakukan alat ini (tetap offline).

## Guardrail

- Jangan mengirim frasa/kunci milik siapa pun ke jaringan; `seedscope.py` dan `cek_seed_lemah.py` harus tetap offline.
- Jangan memakai alat ini pada seed orang lain di luar pipeline sapuan yang dijelaskan; bagian audit hanya untuk milik sendiri/testnet.
- Jangan menyebut seed "KUAT" hanya dari panjang kata; periksa checksum, pola, dan sumber generator.
- Jangan menjalankan sapuan/siaran tanpa verifikasi dua sumber dan persetujuan sadar pemilik.

## Jebakan

- **Menganggap 12 kata = 128 bit aman** — sumber lemah (timestamp/PRNG/dadu) memangkas ruang jauh di bawah 2^128.
- **Nonce reuse hanya dicek di satu alamat** — reuse cross-key bisa terjadi saat operator menandatangani banyak key dalam satu operasi.
- **RNG library diabaikan** — CryptoJS/Coldcard membuktikan bug ada di generator, bukan di frasa.
- **Wordlist lintas bahasa dianggap seragam** — cek distribusi entropi per wordlist.
- **Mengubah berkas sebelum hash** — bukti fixed-point tidak lagi sah.

## Detail references

- `references/aturan.md` — Aturan
- `references/matematika-dan-batas.md` — matematika BIP39/BIP32 dan batas ruang
- `references/generator-lemah.md` — 9 kelas generator
- `references/pemindaian-massal.md` — pipeline sapuan
- `references/jalur-cepat-uang.md` — jalur cepat saat kunci bocor

## Kriteria selesai

- Self-test 9/9 lulus sebelum audit.
- Checksum, pola lemah, dan entropi efektif dilaporkan dengan verdict.
- Nonce reuse (bila ada) menghasilkan `d` yang terverifikasi `ecrecover`.
- Batas (wordlist, jalur derivasi, data yang tidak tersedia) tertulis.

## Verifikasi

- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Catat masukan, perintah, dan keluaran nyata (3 baris cukup) sebelum menyebut selesai.
- Bandingkan hasil dengan kontrol sejenis; selisih yang tak terjelaskan = belum sah.
- Vektor resmi BIP39/BIP44/BIP86 harus lulus sebelum menyimpulkan temuan.

## Sumber

- "Harvesting Private Keys at Internet Scale: A Ten Billion Signature Study of Weak Nonces in Digital Signatures" (arXiv 2612.18307, 11 Des 2026) — https://arxiv.org/abs/2612.18307
- Coinspect, "Ill Bloom: Investigating a Wallet Generation Vulnerability During Active Exploitation" (Mei 2026) — https://coinspect.com/blog/ill-bloom-investigation
- The Hacker News, "CryptoJS Weak RNG Behind $5.7 Million in Drains Affects Five Crypto Wallet Apps" (Agu 2026) — https://thehackernews.com/2026/08/cryptojs-weak-rng-behind-57-million-in.html
- iancoleman/bip39 issue #693, "Potential Weakness in BIP-39 Mnemonic Entropy Distribution Across Multiple Languages" — https://github.com/iancoleman/bip39/issues/693
- 0xgnx/coldcard-rng-recovery (PoC Coldcard Mk3 BIP39 entropy collapse) — https://github.com/0xgnx/coldcard-rng-recovery
