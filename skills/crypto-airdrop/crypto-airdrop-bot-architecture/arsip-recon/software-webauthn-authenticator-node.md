# Software WebAuthn Authenticator — passkey tanpa browser (Node)

**Kelas masalah**: app pakai WebAuthn passkey sebagai satu-satunya auth (Lattice, Edel Runway, dsb).
Jalur lama = CDP Virtual Authenticator via Chrome: berat, butuh browser hidup, dan private key harus
"dicolong" dari authenticator. **Gak perlu.** Authenticator WebAuthn bisa diimplementasi 100% di Node
pakai `crypto` bawaan, hasilnya lebih bagus: **key-nya milik kita**, bisa diekspor, bisa login ulang
berkali-kali tanpa browser.

Verified: Lattice (app.lattice.cash) — 11/11 test crypto PASS. **AKUN ASLI BERHASIL DIBIKIN
Sep 1 2026**: `register/finish` 200 → userId nyata, party Canton ke-bind, re-login passkey jalan,
semua endpoint wallet/rewards kebuka (poin 140 confirmed + 50 pending). Nol Chrome, nol CDP.
Implementasi: `/root/lattice-bot/`. Bagian §9–§13 = temuan dari eksekusi live itu.

---

## 1. Kapan pakai ini vs CDP

| Situasi | Jalur |
|---|---|
| Akun BARU (kita yang bikin passkey) | **Software authenticator (file ini)** — key milik kita |
| Akun LAMA, passkey udah ada di device user | CDP Virtual Authenticator, atau minta user tambah passkey baru |
| Server MAKSA PRF extension (`hmac-secret`) | Lebih ribet; cek dulu apakah ada jalur `passwordEncrypted` |

Kalau `register/begin` balikin `extensions.prf` dan server maksa, software authenticator harus
implement `hmac-secret`. Lattice ngasih pilihan `passwordEncrypted: true` → PRF di-skip, jauh lebih
gampang. Selalu cari jalur non-PRF dulu.

---

## 2. Struktur credential — REGISTRASI (`navigator.credentials.create`)

```
{
  id: base64url(credentialId),
  rawId: base64url(credentialId),
  type: 'public-key',
  response: {
    attestationObject: base64url(CBOR),
    clientDataJSON: base64url(JSON),
    transports: ['internal']
  }
}
```

### attestationObject = CBOR map

```
{ fmt: 'none', attStmt: {}, authData: <bytes> }
```

`fmt:'none'` = self-attestation, diterima server yang gak minta attestation chain. `attStmt` map kosong.

### authenticatorData — byte layout (urutan WAJIB)

```
rpIdHash      32 B   sha256(rpId)      ← rpId, BUKAN origin
flags          1 B
signCount      4 B   big-endian
--- attested credential data, HANYA di create ---
aaguid        16 B   boleh nol semua (platform authenticator generik)
credIdLen      2 B   big-endian
credentialId   N B
cosePublicKey  M B   CBOR COSE_Key
```

**Flags:**
- `create` → `0x45` = UP(0x01) | UV(0x04) | AT(0x40)
- `get`    → `0x05` = UP(0x01) | UV(0x04)  ← TANPA AT

### COSE_Key ES256 (CBOR map, key INTEGER)

```
 1 : 2     kty = EC2
 3 : -7    alg = ES256
-1 : 1     crv = P-256
-2 : x     32 B
-3 : y     32 B
```

### clientDataJSON

```json
{"type":"webauthn.create","challenge":"<base64url dari server APA ADANYA>","origin":"https://app.example.com","crossOrigin":false}
```

**Pitfall besar**: challenge dari server sudah base64url — JANGAN decode/re-encode, salin mentah.
`origin` = origin lengkap (`https://...`), `rpIdHash` = sha256 dari **rpId** (domain saja).
Dua nilai berbeda, paling sering ketuker.

---

## 3. Struktur credential — LOGIN (`navigator.credentials.get`)

```
{
  id, rawId, type: 'public-key',
  response: {
    authenticatorData: base64url(...),   // flags 0x05, TANPA attested data
    clientDataJSON:    base64url(...),   // type: 'webauthn.get'
    signature:         base64url(...),
    userHandle:        <userId dari begin> | null
  }
}
```

Signature:

```js
const base = Buffer.concat([authData, sha256(clientDataJSON)]);
const sig  = crypto.sign('sha256', base, { key: privateKey, dsaEncoding: 'der' });
```

`dsaEncoding: 'der'` WAJIB — WebAuthn ES256 pakai DER, bukan raw r||s. Default Node sudah `der`,
tapi tulis eksplisit biar gak kejebak kalau default berubah.

**signCount harus NAIK tiap `get()`** dan dipersist ke file secret. Server bisa nolak replay kalau
counter mandek/mundur.

---

## 4. CBOR encoder minimal (tanpa dependency)

Cukup dukung: unsigned int (major 0), negative int (1), byte string (2), text string (3),
array (4), map (5). Head: `major<<5 | len` untuk len<24; `|24`+1B; `|25`+2B BE; `|26`+4B BE.
Pakai `Map` JS untuk map dengan key integer (COSE) supaya urutan & tipe key terjaga —
object JS otomatis jadi key string dan itu SALAH untuk COSE_Key.

---

## 5. Test offline yang wajib ada (sebelum nyentuh API)

Semua ini bisa diverifikasi tanpa server sama sekali:

1. `clientDataJSON` parse balik → `type` benar, `challenge` identik, `origin` benar.
2. `attestationObject` mengandung `sha256(rpId)`; baca `flags` di offset+32 → cek bit UP/UV/AT.
3. **`crypto.verify` signature dari `get()` pakai public key sendiri** → ini bukti matematis
   authenticator-nya benar. Kalau ini PASS, server hampir pasti nerima.
4. `signCount` naik tiap `get()`.
5. Panjang byte: publicEd25519 = 32, secp256k1 compressed = 33, IV AES-GCM = 12, salt = 32.
6. AES-GCM roundtrip: dekrip private key pakai master key → derive public → cocok dengan yang dikirim.

Contoh lengkap: `/root/lattice-bot/scripts/test-crypto.js` (11 test).

**Kenapa wajib**: tiap percobaan `register/finish` yang gagal berpotensi membakar invite code.
Test offline gratis; kegagalan live mahal.

---

## 6. Pitfalls Node crypto yang bikin gagal

| Gejala | Sebab | Fix |
|---|---|---|
| `Invalid key object type public, expected private` | `crypto.createPublicKey(publicKey).export({type:'spki'})` dipanggil pada objek yang salah, atau `.export({type:'pkcs8'})` pada public key | Export langsung dari objek yang tepat: `publicKey.export({type:'spki',format:'der'})` |
| Butuh secp256k1 **compressed** 33 byte, Node gak nyediain | Node tidak expose titik terkompres | Rakit manual dari JWK: `prefix = (y[y.length-1] % 2 === 0) ? 0x02 : 0x03`, lalu `Buffer.concat([prefix, x])` |
| AES-GCM hasil Node ditolak WebCrypto | WebCrypto `AES-GCM` = `ciphertext ‖ authTag` dalam satu buffer | `Buffer.concat([cipher.update+final, cipher.getAuthTag()])`; saat dekrip, potong 16 byte terakhir sebagai tag |
| Ed25519 sign gagal | Ed25519 tidak pakai hash algorithm | `crypto.sign(null, msg, key)` — argumen pertama `null`, signature 64 byte |

---

## 7. Skema penyimpanan akun (3 file, chmod 600)

Pisahkan identitas / secret / session — pola yang sama dipakai Nuxaris:

- `data/accounts.json` — identitas: username, userId, partyId, fingerprint, inviteCode,
  credentialId, public keys. **Tanpa secret.**
- `config/secret-<user>.json` — `passkey.privateKeyPem` (P-256), masterKey, Ed25519 seed+PEM,
  secp256k1 PEM, passwordSalt, payload terenkripsi persis yang dikirim ke server, `signCount`.
- `config/session-<user>.json` — accessToken, csrfToken, cookies, credentialIds, lastRefresh.

Guard `saveAccounts()`: **tolak menimpa data non-kosong dengan list kosong**, dan merge-by-username
dengan isi disk (in-memory menang untuk key yang sama, entri disk-only dipertahankan). Ini pelajaran
mahal dari insiden `registered.json` Nuxaris.

---

## 8. Alur register lengkap (referensi Lattice)

```
GET  /api/v1/wallet/invites/status            → {required:true}
POST /api/v1/auth/register/begin {username, inviteCode}
                                              → {options.publicKey{challenge,rp.id,user.id}, sessionToken}
     software create() → {credential, keys}
     createWalletBundle(password) → {secrets, payload}
POST /api/v1/auth/register/finish {sessionToken, credential, ...payload}
                                              → {userId, username, partyId, accessToken, csrfToken}
GET  /api/v1/auth/me                          → token fresh + partyId final + credentialIds
```

Kalau `finish` gagal → **WAJIB** `POST /register/cancel {sessionToken}` supaya username tidak
tersangkut dan bisa dipakai ulang. Terbukti berguna: percobaan pertama gagal karena format key,
username tetap bisa dipakai di percobaan kedua.

Login ulang:

```
POST /api/v1/auth/login/begin {}              → {options.publicKey{challenge,rpId}, sessionToken}
     software get({keys, challenge, origin})
POST /api/v1/auth/login/finish {sessionToken, credential}
                                              → {userId, partyId, accessToken, csrfToken}
```

`status.js` pattern: coba endpoint ringan dengan token tersimpan; kalau 401/403 → auto `loginOne()`
(passkey software) → ulangi. Tidak perlu campur tangan user, tidak perlu browser.

---

## 9. AMBIL SCHEMA DARI SERVER, JANGAN NEBAK DARI BUNDLE

Sebelum menyusun payload, POST `{}` ke endpoint yang divalidasi (huma/Go, FastAPI, dsb).
Response 400 sering memuat **JSON Schema lengkap**: nama field, tipe, deskripsi panjang byte,
dan mana yang required. Jauh lebih akurat daripada membaca bundle terminifikasi.

Contoh Lattice `register/finish` — semua field base64url:
`sessionToken`, `credential`, `publicSigningKey` (secp256k1 compressed 33 B),
`publicEd25519Key` (32 B), `masterEncryptedSigningKey`, `masterKeyIv` (12 B),
`masterEncryptedEd25519PrivateKeyPkcs8`, `masterKeyIvEd25519PrivateKeyPkcs8`,
`wrappedMasterKey`, `wrappedMasterKeyIv`, `passwordSalt` (32 B), `passwordEncrypted`, `prfEnabled`.

Setelah itu, biarkan pesan error **spesifik** server menyelesaikan sisanya (lihat §10).

---

## 10. PITFALL: private key yang dienkripsi WAJIB raw scalar, BUKAN PKCS8 DER

Tembakan pertama `register/finish` ditolak dengan pesan yang isinya aritmetika byte:

```
400 — masterEncryptedSigningKey must be 48 bytes (32-byte key + 16-byte GCM tag)
```

Penyebabnya: yang dienkripsi adalah PKCS8 DER secp256k1 (~150 byte). Server mau **raw scalar 32 byte**:

```js
const d = privateKey.export({ format: 'jwk' }).d;   // base64url
const rawScalar = Buffer.from(d, 'base64url');       // 32 byte → INI yang dienkripsi
```

**Aturan umum**: kalau error menyebut panjang byte, itu hadiah — `48 = 32 + 16` langsung memberi tahu
plaintext-nya harus 32 byte. Sebelum tembak ulang, ukur SEMUA ciphertext & public key dan cocokkan
dengan target yang disebut server:

```
masterEncryptedSigningKey  48 B  (32 raw scalar + 16 tag)
publicSigningKey           33 B  (secp256k1 compressed)
publicEd25519Key           32 B
IV (semua)                 12 B
passwordSalt               32 B
```

Catatan: Ed25519 private key tetap dikirim sebagai **PKCS8 DER** (nama fieldnya memang
`...PrivateKeyPkcs8`) → ciphertext 64 B. Jadi jangan pukul rata semua key jadi raw; ikuti nama field.

---

## 11. PITFALL: header versi klien wajib, kalau tidak SEMUA endpoint 401

Setelah akun jadi, **setiap** `/api/v1/*` balas `401 not authenticated` padahal Bearer token RS256-nya
valid dan belum kedaluwarsa. Sebabnya ada di middleware fetch bundle:

```js
Hr = "X-Canton-Wallet-Client-Version"; Yr = "0.0.106";
onRequest({ request }) { request.headers.set(Hr, Yr); ... }
```

**Aturan diagnosa**: token valid + belum expired + 401 merata di endpoint yang tidak berhubungan
= BUKAN masalah auth. Langkahnya:
1. Decode payload JWT, buktikan `exp` masih di masa depan (jangan asumsi expired).
   Lattice: `typ: wallet-access+jwt`, umur ~15 menit.
2. Baca request interceptor klien (`onRequest` / `beforeRequest` / axios interceptor) di bundle,
   grep `headers.set(` dan `"X-`.
3. Replikasi **semua** header yang dia set — client-version, app-id, device header.

Nilai versinya bisa di-cross-check live: sama dengan `backendBuild.releaseVersion` di
`GET /api/v1/system/network/status`.

---

## 12. Party binding Canton (3 langkah, butuh Ed25519 key)

Akun baru punya `partyId: null`, dan endpoint aset balas `401 user has no party bound`.
Tiru alur app (fungsi `Ql` di bundle):

```
1. POST /api/v1/wallet/parties/topology/generate {publicKeyBase64, partyHint: username}
   → {partyId, fingerprint, multiHash, topologyTransactions}
2. sig = ed25519_sign(Buffer.from(multiHash, 'base64'))    // 64 byte → base64
3. POST /api/v1/wallet/parties/topology/submit {signatureBase64, fingerprint, topologyTransactions}
   → {partyId}
```

`publicKeyBase64` = Ed25519 public **raw 32 byte** base64. `partyId` = `<partyHint>::1220<sha256(pub)>`
— prefix multihash `1220` sama seperti Nuxaris/Rocky/Grofty.

### PITFALL: WAJIB login ulang setelah binding
Access token yang dicetak **sebelum** binding tidak membawa `party_id`. Akibatnya `/wallet/assets`
tetap `401 user has no party bound` meskipun `/wallet/parties` sudah menampilkan party-nya.
Urutan wajib:

```
register  →  bind-party  →  login (refresh token)  →  endpoint lain
```

Buktikan dengan decode payload JWT baru dan pastikan `party_id` ada. Skrip terpisah:
`bind-party.js` (dengan `--all` untuk semua akun yang `partyId` masih null).

Endpoint yang terbuka setelah rantai lengkap: `/wallet/parties`, `/wallet/balances?partyId=`,
`/wallet/holdings`, `/wallet/assets`, `/wallet/rewards/summary` (`confirmedPoints`/`pendingPoints`),
`/wallet/invites/code`, `/system/features/me`.

### Catatan: `/auth/me` bisa tetap 401 walau semua endpoint lain OK
Di Lattice `/api/v1/auth/me` tetap `401 not authenticated` meski `/wallet/*` semua jalan — kemungkinan
butuh cookie sesi browser yang tidak terbit di alur pure-API. **Ini bukan blocker**: `partyId` bisa
diambil dari `/wallet/parties`, dan token JWT-nya sendiri sudah memuat `party_id`. Jangan kejar `/me`
kalau fungsinya sudah tergantikan — laporkan sebagai sisa yang tidak menghalangi.

---

## 13. Aturan operator: setengah jadi ≠ jadi

Operator: *"gue gak mau tau pengen semuanya lengkap dan party idnya ada"*. Baris akun dengan
`partyId: null` TIDAK dihitung selesai. Untuk kerja provisioning akun, "beres" berarti rantai
identitasnya lengkap dan endpoint datanya benar-benar menjawab — bukan sekadar panggilan signup
balas 200. Kejar seluruh rantai dalam sekali jalan sebelum melapor.

**Uji tembak 1 akun dulu** saat alur `finish` belum pernah terbukti live: sampaikan terus terang
bahwa lolos test lokal ≠ server menerima, minta 1 invite code untuk kalibrasi, baru batch sisanya.
Ini yang menyelamatkan sesi ini — kegagalan format key ketemu di akun pertama, bukan di 10 akun.
