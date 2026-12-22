# PoC Move / Sui — resep yang terbukti

Dipakai saat target adalah paket Move (Sui) dan repo menyediakan test harness sendiri.
Jalankan **di repo target** supaya `public(package)` dan modul `#[test_only]` bisa dipanggil.

## 1. Jangan percaya signature hardcoded di test repo
Fixture signature di test sering **usang**: test bawaan gagal dengan `ETHRESHOLD_TOO_LOW` /
`abort code 10010` walau kontraknya benar. Itu artefak test, bukan bug.
Diagnosis cepat:
```bash
sui move test 2>&1 | grep -E "ETHRESHOLD_TOO_LOW|Test result"
```
Kalau mayoritas kegagalan adalah `ETHRESHOLD_TOO_LOW` pada jalur `withdraw`, anggap fixture yang basi.

## 2. Cetak digest, lalu tandatangani di luar Move
Move tidak bisa menandatangani; jadi cetak digest dari dalam test, ambil hex-nya, sign di Python.
```move
#[test]
fun poc_print_digest() {
    let msg = active_vault::keccak_message<SUI_TEST>(1, 1, ALICE, 50_000000000, BOB, b"aaaa");
    std::debug::print(&sui::hex::encode(msg));
}
```
```bash
sui move test poc_print_digest 2>&1 | grep "\[debug\]"
```
Output `[debug]` adalah **hex dari string hex** (encode dua kali). Decode dulu:
```python
from binascii import unhexlify
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

digest = unhexlify(unhexlify(encoded_hex).decode())          # hex ganda -> 32 byte
try:
    sig = Ed25519PrivateKey.from_private_bytes(SK).sign(digest)
    Ed25519PublicKey.from_public_bytes(PK).verify(sig, digest)   # bukti sebelum dipakai
except Exception as e:
    print("verify gagal", e)
print(sig.hex())
```
`cryptography` dan `Crypto.Hash.keccak` tersedia; `nacl` tidak. Verifikasi signature dengan public
key **sebelum** menempelkannya ke test — kalau tidak, kegagalan test ambigu antara sig salah dan bug.

## 3. Jebakan API Move yang bikin kompilasi gagal
| Gejala | Sebab | Perbaikan |
|---|---|---|
| `expected a single type` / `Invalid type for local` | fungsi `user_entry::*` mengembalikan **unit**, bukan `Balance<T>` | jangan `let b = ...`; panggil langsung |
| `Invalid call of 'sui::balance::value'` | dipanggil sebagai method | `balance::value(&b)` |
| `Invalid call of 'sui::coin::from_balance'` | `Balance` bukan `Coin` | `coin::from_balance(b, ctx)` |
| `cannot infer type` pada `vector::empty<vector<u8>>()` | literal kosong | tetap beri tipe eksplisit atau pakai `vector[...]` |

## 4. Bentuk test PoC (satu PoC + satu kontrol, bukan satu test saja)
```move
#[test]
fun poc_<mekanisme>() { /* kondisi penyerang -> assert efek terjadi */ }

#[test]
#[expected_failure(abort_code = dvault::active_vault::EXXXX)]
fun control_<kelas_sama>() { /* kondisi normal -> harus abort */ }
```
Kontrol **wajib se-kelas**: hanya parameter kondisi penyerang yang berbeda dari PoC.

## 5. Determinisme & bukti
```bash
for i in 1 2 3; do
  echo "=== run $i $(date -u +%FT%TZ) ===" >> findings/POC-3x.txt
  sui move test poc_ 2>/dev/null | grep -E "\[ PASS|\[ FAIL|Test result" >> findings/POC-3x.txt
done
```
Sertakan juga salinan harness (`tests/poc_*.move`) sebagai lampiran laporan.

## 6. Verifikasi on-chain (Sui)
JSON-RPC publik sudah **deprecated** (`-32601 Method not found`). Pakai GraphQL:
```bash
curl -s https://graphql.mainnet.sui.io/graphql -H 'Content-Type: application/json' -d '{
 "query":"{ events(filter:{type:\"0xPKG::modul::EventName\"}) { nodes { contents { json } } } }"}'
```
Query lain yang berguna:
```graphql
{ objects(filter:{type:"0xPKG::modul::Config"}) { nodes { address asMoveObject { contents { json } } } } }
{ object(address:"0xOBJ") { asMoveObject { contents { json } } } }
```
Ini cara membuktikan/menyanggah klaim triager (jumlah vault, threshold, signer, saldo) tanpa
mempercayai balasan platform — dan angka itu yang dipakai di laporan.
