# Path, vektor, dan uji silang

## Path & encoding (wajib persis)

| Chain | Path | Encoding |
|---|---|---|
| BTC legacy | `m/44'/0'/0'/0/i` | hash160 → base58check v0x00 |
| BTC P2SH-P2WPKH | `m/49'/0'/0'/0/i` | `OP_0 <h160>` → hash160 → base58check v0x05 |
| BTC P2WPKH | `m/84'/0'/0'/0/i` | bech32 hrp `bc`, witver 0 |
| BTC P2TR | `m/86'/0'/0'/0/i` | x-only + tweak BIP341 (lift y genap) → bech32m |
| ETH | `m/44'/60'/0'/0/i` | keccak256(pub[1:])[-20:], EIP-55 |
| TRON | `m/44'/195'/0'/0/i` | keccak256(pub[1:])[-20:], prefix 0x41, base58check |
| SOL | `m/44'/501'/i'/0'` | SLIP-0010 ed25519 (semua hardened), base58 |
| LTC | `m/84'/2'/0'/0/i` | bech32 hrp `ltc` |

Seed: PBKDF2-HMAC-SHA512, pass=mnemonic ternormalisasi, salt `mnemonic`+passphrase, 2048 iterasi, 64 byte.
Master: HMAC-SHA512(`Bitcoin seed`, seed) → IL privkey, IR chaincode. CKDpriv normal memakai pubkey terkompres;
hardened memakai `0x00||priv||index`.

## Vektor (mnemonic `abandon … about`, passphrase `TREZOR` untuk vektor seed)

| Uji | Nilai |
|---|---|
| seed PBKDF2 | `c55257c360c07c72029aebc1b53c05ed0362ada38ead3e3e9efa3708e53495531f09a6987599d18264c1e1c92f2cf141630c7a3c4ab7c81b2f001698e7463b04` |
| btc44 i0 | `1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA` |
| btc49 i0 | `37VucYSaXLCAsxYyAPfbSi9eh4iEcbShgf` |
| btc84 i0 | `bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu` |
| btc86 i0 | `bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr` |
| eth i0 | `0x9858EfFD232B4033E47d90003D41EC34EcaEda94` |
| privkey `00…01` → eth | `0x7E5F4552091A69125d5DfCb7b8C2659029395Bdf` |

Semua nilai itu milik mnemonic yang SAMA — jangan mengarang vektor; kalau butuh vektor lain, ambil dari BIP.

## Resep uji silang (implementasi kedua)

```python
from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes, Bip84, Bip84Coins, Bip86, Bip86Coins
b = Bip44.FromSeed(seed, Bip44Coins.BITCOIN).Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT)
b.AddressIndex(i).PublicKey().ToAddress()
```

- SOL: `.Account(i).Change(CHAIN_EXT)` — bagian berjalan adalah **Account**, lalu `0'` tetap.
- Uji 12 indeks × 8 chain, bukan satu indeks: cacat lift-y taproot hanya muncul di sebagian indeks dan lolos
  bila hanya indeks 0 diuji.
- Nilai uji silang tidak boleh dijadikan sumber kebenaran tanpa vektor resmi: vektor resmi dulu, silang sebagai
  jaring tambahan.

## Cacat kripto yang pernah menggigit

1. **Taproot tanpa lift-y**: internal key ganjil wajib dinegasikan (`k = N - k`) supaya titik internal ber-y genap,
   baru `t = tagged_hash("TapTweak", xonly)` dan `Q = P + tG`. Tanpa itu ~setengah alamat salah.
2. **`tagged_hash` salah bentuk**: `sha256(sha256(tag)||sha256(tag)||msg)`, bukan `sha256(tag+msg)`.
3. **bech32m**: konstanta `0x2BC830A3`; bech32 biasa (`1`) untuk P2WPKH. Tertukar = checksum gagal.
4. **RIPEMD160 hilang dari hashlib OpenSSL 3** → `Crypto.Hash.RIPEMD160`.
5. **xpub**: `b58decode_check` 78 byte, versi `0488b21e`/`049d7cb2`/`04b24746`, kunci publik terkompres; turunkan
   `c = I[32:]` dan titik `= IL*G + parent` — jangan lupa memperbarui `kunci` setiap langkah.
6. **Privkey mode**: validasi `0 < k < N`; untuk SOL 32 byte hex adalah ed25519, bukan secp.
