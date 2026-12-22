# Software WebAuthn Authenticator (tanpa Chrome/CDP) — kasus Lattice / wallet Canton

Kelas masalah: platform yang auth-nya **WebAuthn passkey saja** (tidak ada email/password),
misal Lattice (app.lattice.cash, wallet Canton mainnet) dan Edel Runway.

Pendekatan lama untuk Edel = CDP Virtual Authenticator (butuh Chrome, private key harus
diekstrak dari browser). **Itu tidak perlu.** Passkey bisa dibuat 100% di Node dengan
`node:crypto` + encoder CBOR mini, jadi private key milik kita sendiri dan bisa diekspor
(bisa login ulang kapan saja tanpa browser). Terbukti live Sep 1 2026: akun `indomierendang`
terdaftar + party Canton ke-bind, poin 140 confirmed + 50 pending.

## Pola implementasi (`lib/webauthn.js` + `lib/cbor.js`, zero npm dependency)

```
keypair    : crypto.generateKeyPairSync('ec', { namedCurve: 'prime256v1' })   // ES256 / P-256
COSE_Key   : {1:2, 3:-7, -1:1, -2:x(32B), -3:y(32B)}
authData   : sha256(rpId) || flags || signCount(4B BE) || aaguid(16B)
             || credIdLen(2B BE) || credId || COSE_Key        (bagian setelah aaguid: create saja)
flags      : create = 0x45 (UP|UV|AT) · get = 0x05 (UP|UV)
attestation: CBOR map { fmt:"none", attStmt:{}, authData }
signature  : ECDSA-SHA256 atas (authData || sha256(clientDataJSON)), dsaEncoding:'der'
clientData : {type:"webauthn.create"|"webauthn.get",
              challenge:<base64url dari server APA ADANYA>, origin, crossOrigin:false}
encoding   : SEMUA field base64url
```

`signCount` wajib naik setiap operasi `get()`.

Uji offline dulu sebelum menembak server (11 assert yang terbukti berguna): CBOR fmt=none,
panjang rpIdHash, flag AT/UV/UP, verifikasi signature pakai public key sendiri, roundtrip
AES-GCM, unwrap master key dari password (PBKDF2-SHA256 600k), fingerprint Canton
`"1220" + sha256(publicKey)`.

## Tiga syarat yang TIDAK kelihatan dari recon (semuanya bikin gagal)

### 1. Panjang plaintext kunci beda per field walau namanya mirip

Server menolak dengan pesan sangat spesifik — baca angkanya, jangan asal ganti format:

```
400 — masterEncryptedSigningKey must be 48 bytes (32-byte key + 16-byte GCM tag)
```

Artinya field itu = enkripsi **RAW SCALAR 32 byte**, bukan PKCS8 DER (~150 byte).
Ambil scalar dari JWK: `Buffer.from(privateKey.export({format:'jwk'}).d, 'base64url')`.
Tapi field yang namanya berakhiran `...Pkcs8` **tetap** PKCS8 (ciphertext 64 byte).

Verifikasi panjang SEBELUM menembak ulang:

```
masterEncryptedSigningKey            → ciphertext 48 byte  (raw scalar 32 + tag 16)
masterEncryptedEd25519PrivateKeyPkcs8 → ciphertext 64 byte  (PKCS8)
publicSigningKey                     → 33 byte (secp256k1 COMPRESSED)
publicEd25519Key                     → 32 byte
passwordSalt                         → 32 byte
```

Pitfall Node: `crypto.createPublicKey(pub).export({type:'spki'})` **tidak** memberi titik
terkompres, dan `createPublicKey(publicKey)` pada objek public bisa error
`Invalid key object type public, expected private`. Rakit sendiri dari JWK:
prefix `0x02`/`0x03` (dari parity byte terakhir `y`) + `x` 32 byte.

### 2. Header versi klien wajib di SEMUA endpoint (bukan hanya auth)

Dari bundle frontend: `Hr = "X-Canton-Wallet-Client-Version"`, `Yr = Yt("0.0.106")`,
dipasang di interceptor `onRequest` untuk setiap request. Tanpa header ini **semua**
`/api/v1/*` balas 401 walaupun Bearer token valid dan belum kedaluwarsa (JWT `exp` masih jauh).

Gejala menipu: 401 merata → mudah disalahartikan sebagai "token salah". Cek dulu apakah
frontend menambahkan header custom di interceptor sebelum menyalahkan token.

### 3. Party Canton harus di-bind manual, lalu WAJIB login ulang

Setelah register, `partyId` masih `null` dan endpoint aset menolak dengan
`user has no party bound`. Alur binding (dari fungsi `Ql` di bundle):

```
1. POST /api/v1/wallet/parties/topology/generate {publicKeyBase64, partyHint}
   → {partyId, fingerprint, multiHash, topologyTransactions}
2. sig = Ed25519.sign(Buffer.from(multiHash,'base64'))      // 64 byte → base64
3. POST /api/v1/wallet/parties/topology/submit
   {signatureBase64, fingerprint, topologyTransactions}
```

**Token lama tidak membawa `party_id`.** Setelah submit sukses, `/wallet/assets` MASIH
menolak sampai login ulang; token baru punya `party_id` di payload JWT.

Urutan wajib: `register` → `bind-party` → `login` (refresh token) → endpoint lain.

## `/auth/me` 401 bukan blocker

Pada alur pure-API, `GET /api/v1/auth/me` tetap 401 walau semua endpoint lain 200 —
kemungkinan butuh cookie sesi browser yang tidak keluar di alur ini (cookie jar kosong).
Jangan kejar. `partyId` diambil dari `GET /api/v1/wallet/parties`, dan token JWT sendiri
sudah memuat `party_id`. Fungsinya tergantikan penuh.

## Struktur penyimpanan 3-file per akun (chmod 600)

```
data/accounts.json           identitas: username, userId, partyId, fingerprint,
                             inviteCode, credentialId, partyBoundAt, status
config/secret-<user>.json    passkey.privateKeyPem (P-256), masterKeyB64,
                             ed25519PrivatePem + seedHex, signingPrivateRawHex + Pem,
                             passwordSaltB64, encryptedPayload, party{...}
config/session-<user>.json   accessToken (membawa party_id), csrfToken, cookies,
                             credentialIds, partyId, lastRefresh
```

Beda penting dari Nuxaris/Rocky/Grofty: **tidak ada mnemonic**. Recovery hanya dari
passkey + password, jadi `config/secret-*.json` adalah satu-satunya jalan pulih — backup wajib.

## Trik recon yang paling produktif

**POST body kosong `{}` ke endpoint yang divalidasi schema** (huma/Go, NestJS, dsb) →
error 400 sering memuat JSON Schema lengkap: nama field, tipe, panjang. Jauh lebih akurat
daripada menebak dari bundle minified. Ini cara schema `register/finish` Lattice didapat.

Register `begin` yang balas `403 invalid or expired invite code` = **kabar baik**: berarti
seluruh rantai sebelum gate invite sudah benar. Bedakan "ditolak gate" dari "payload salah".

Script `register.js` sebaiknya memanggil `register/cancel` otomatis saat gagal agar username
tidak terpakai sia-sia dan bisa dicoba ulang dengan payload yang sudah diperbaiki.
