# Akun make.fun: login wallet, step-up, hapus akun

Dipakai saat harus masuk ke akun lewat browser (bukan API key), mengubah identitas akun, atau membuang
akun lama untuk pindah wallet.

## Peta endpoint (semua di `make.fun`)

| kebutuhan | endpoint | catatan |
|---|---|---|
| identitas akun + email + entri + saldo | `GET /api/me` | `contact.email` null = belum ada email terverifikasi |
| wallet akun | `GET /api/me/wallets` | `signs_in: true` = wallet itu bisa dipakai step-up |
| set email | `POST /api/me/contact {email}` | **butuh step-up** |
| kirim/konfirmasi kode | `POST /api/me/contact/email/send` · `/confirm {code}` | kode 6 digit, 5 percobaan |
| challenge step-up | `POST /api/me/step-up {ticket, wallet}` | balas `id` + `message` |
| hapus akun | `POST /api/account-deletion/start` → `preview {token}` → `confirm {token}` | `start` mengirim tautan ke email terverifikasi |
| tarik entri (jalan pintas) | `DELETE /api/competitions/{slug}/final-entry` | menghapus peluang di bounty itu |
| akun baru dari wallet | `POST /api/auth/solana/key {walletAddress, message, signature, name}` | `message` = `solana.sign_in_statement` dari `GET /api/auth/methods` |

## Alur hapus akun (yang benar)

1. Pastikan email terverifikasi ada. Kalau `contact.email` null: set email → step-up → `send` → baca kode dari inbox
   (`agent_fetch.py bb1 --json`, spam ikut) → `confirm`.
2. Cek penghalang lebih dulu dengan `POST /api/account-deletion/start` lewat **cookie sesi web** (bukan API key).
   `409 deletion_refused` + `refusals[].code = running_competition` = belum bisa; `detail` memuat daftar slug.
   Ambil `deadline` tiap slug (`GET /api/competitions/<slug>`), urutkan, laporkan tanggal terjauh.
3. Bila bersih: `start` (maks 3/jam — `429` berarti tunggu, jangan ulang), buka tautan dari email,
   `preview {token}` untuk melihat apa yang dihapus/disimpan, lalu `confirm {token}` (tidak bisa dibatalkan).
4. Baru setelah terhapus: buat wallet baru (`nacl` ed25519, simpan 0600), lalu `POST /api/auth/solana/key`.
   Simpan API key baru ke berkas terpisah (mis. `kredensial.json.baru`) — API key lama mati bersama akun.

## Login web dengan wallet sendiri (tanpa ekstensi)

Situs memakai Wallet Standard. Di halaman yang sudah dimuat, daftarkan provider:

```js
const acc = { address: PUB, publicKey: PK_BYTES, chains: ['solana:mainnet'],
              features: ['standard:connect','solana:signMessage','solana:signTransaction'] };
const mk = () => ({ version:'1.0.0', name:'Phantom', icon:'data:image/svg+xml;base64,PHN2Zy8+',
  chains:['solana:mainnet'], accounts:[acc], features:{
    'standard:connect': { version:'1.0.0', connect: async () => ({ accounts:[acc] }) },
    'solana:signMessage': { version:'1.0.0', signMessage: async (input) => {
        window.__pendingSign = b64(input.message);           // ditandatangani di luar browser
        const sig = await new Promise(r => { window.__signResolve = r; });
        return [{ signature: b58dec(sig), signedMessage: input.message }]; // WAJIB Uint8Array
    } } } });
[window, document].forEach(t => t.dispatchEvent(
  new CustomEvent('wallet-standard:register-wallet', { detail: ({register}) => register(mk()) })));
window.addEventListener('wallet-standard:app-ready', e => e.detail.register(mk()));
```

Lalu: klik Sign in → pilih wallet → ambil `window.__pendingSign` (base64) → tanda tangani ed25519 di Python →
`window.__signResolve('<base58>')`.

### Pitfall yang menelan waktu

- **`publicKey` harus byte asli pubkey.** Isi nol/placeholder membuat verifikasi gagal walau signature benar.
- **`signature` harus `Uint8Array`**, bukan string base58. String menghasilkan `The sign-in did not finish.`
- Daftarkan **sebelum** modal login dibuka: deteksi wallet terjadi saat modal dirender, jadi inject lalu buka modal
  (atau reload + inject sebelum klik). Kalau modal sempat bilang *"No Solana wallet found"*, tutup dan ulangi.
- Ambil cookie sesi untuk skrip lewat CDP `Network.getAllCookies` (cookie sesi `HttpOnly` tidak terlihat di
  `document.cookie`) dan simpan 0600.

## Verifikasi

- `GET /api/me` dari dalam halaman (`fetch('/api/me', {credentials:'include'})`) harus balas 200 + handle benar.
- Step-up sukses ditandai request semula balas 200 (bukan hanya `POST /api/me/step-up` 200/201).
- Hapus akun sukses: `confirm` 200 dan `GET /api/me` sesudahnya 401.
