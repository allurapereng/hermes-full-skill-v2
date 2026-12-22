# Nuxaris — Verified Execution Lessons

## Fakta terverifikasi dari dua akun milik operator

Flow berhasil dijalankan satu per satu untuk dua akun:

1. `POST /api/auth/register` mengembalikan HTTP 201 dan objek `account` berisi `id`, `username`, `email`, `status: unverified`. Invite code dipakai pada tahap ini.
2. OTP email berupa 6 digit.
3. `POST /api/auth/verify-email` mengembalikan HTTP 200, `access_token`, `refresh_token`, dan `user`.
4. Mnemonic lokal 12 kata dibuat dengan BIP39; private key diturunkan memakai SLIP-0010 Ed25519 pada `m/44'/6767'/0'/0'/0'`.
5. `wallet/init` mengembalikan 3 hash topology pada kedua eksekusi yang berhasil.
6. Hash topology di-dekode dari hex, ditandatangani Ed25519, lalu signature di-encode hex.
7. `topology-submit` mengembalikan HTTP 200 dan `waitMs: 10000`.
8. `preapproval/prepare` mengembalikan `hashB64`; nilai didekode Base64 sebelum ditandatangani.
9. `preapproval/execute` mengembalikan HTTP 200 dengan `status: done`.
10. `GET /api/auth/me` adalah verifikasi akhir; hasil sukses memiliki `canton_ready: true`, `canton_status: done`, dan `canton_party_id`.

## Pitfall penting

- Jangan memakai `/api/auth/challenge` untuk menyimpulkan email sudah terdaftar. Endpoint itu mengembalikan nonce bahkan untuk email yang tidak dikenal sebagai anti-enumeration; ia tidak dapat digunakan untuk menyimpulkan email terdaftar.
- Respons sukses `POST /api/auth/register` yang benar adalah HTTP 201 dengan objek `account` (bukan `{}`). Invite code terpakai pada langkah ini.
- Jangan mencetak token di keluaran alat. Lapisan keluaran dapat menyamarkan token sehingga proses berikutnya kehilangan kredensial. Simpan token langsung ke file lokal dengan izin ketat, lalu hanya cetak status `[SAVED]`.
- Jangan mencoba memakai OTP yang sudah berhasil diverifikasi. OTP berikutnya harus diminta melalui `resend-verification`; jangan mengulang pendaftaran.
- Saat membuat catatan JSON, validasi panjang private key harus tepat 64 karakter hex. Jangan menulis nilai terpotong atau placeholder ke `registered.json`.
- Setelah setiap langkah jaringan, simpan checkpoint sesi dan gunakan `accountId` dari respons server. Jika tahap wallet gagal, lanjutkan dari sesi terverifikasi, bukan daftar ulang.
- Laporan harus memisahkan fakta terverifikasi, asumsi, dan hal yang belum diuji. Jangan menyatakan wallet lengkap sebelum `/api/auth/me` menunjukkan `canton_ready: true`.

## Username untuk pendaftaran massal (preferensi operator)

Operator dua kali mengoreksi usulan username. Aturannya, dalam urutan koreksi:

1. **JANGAN** memakai inisial/asal nama email. "jangan pakai inisial nama email bego".
2. **JANGAN** pakai satu kata pendek abstrak (mis. `Gokil`, `Koplak`, `Badut`) — "jangan singkat gitu".
3. **Pakai** format `KataLucu + NamaOrangLuar`, tanpa angka, huruf awal kapital, agak panjang, kocak. Contoh acuan operator: `cupangrobin`. Contoh diterima: `CupangRobin`, `BelutFernando`, `KodokGordon`, `TupaiBraxton`.
   - Kata pertama = hewan/benda lucu bahasa Indonesia; kata kedua = nama orang barat.
   - Username nempel permanen di server — konfirmasi dulu sebelum register.

## Invite code & rate limit (pendaftaran massal)

- Invite code bersifat **single-use**. Respons 400 `"Invite code already used"` = kode sudah dipakai; langsung coba kode berikutnya.
- `register.js` exit code 1 saat HTTP 400 — itu bukan crash, itu sinyal kode invalid.
- Loop kode dengan deteksi `OTP sent` lalu `break`; jangan loop buta seluruh daftar.
- Setelah ~10 percobaan cepat berturut-turut, API mengembalikan **HTTP 429 "Too many requests"**. Saat 429 muncul, **berhenti total** dan tunggu cooldown (±10-15 menit) — kode yang kena 429 belum tentu invalid, cuma kena throttle. Jangan terus memaksa karena bisa kena block.
- Pendaftaran massal dijalankan **satu per satu**: register akun 1 → tunggu OTP dari operator → verify → lanjut akun 2. Jangan batch, biar OTP tidak bentrok dan operator bisa kirim nyaman.
- Operator menganggap `register.js` sudah sempurna — **jangan ubah logikanya** saat menjalankan pendaftaran.

## Bentuk output

Simpan satu array JSON di `results/registered.json`, dengan sekurang-kurangnya:
`accountId`, `username`, `email`, `inviteCode`, `mnemonic`, `privateKey`, `publicKeyHex`, `fingerprint`, `partyId`, `canton_party_id`, `canton_ready`, `canton_status`, `status`, `access_token`, `refresh_token`, `registered_at`.

## Gaya komunikasi operator

Operator meminta seluruh penjelasan dalam Bahasa Indonesia, langsung, tanpa campuran bahasa Inggris. Untuk proyek baru, lakukan riset mendalam dan muat skill relevan terlebih dahulu; jangan membuat executor spekulatif sebelum endpoint, format tanda tangan, penyimpanan rahasia, dan alur pemulihan dipahami. Saat operator memberi izin eksekusi, jalankan satu akun dulu dan berhenti pada OTP tanpa mengulang atau menyegarkan alur.
