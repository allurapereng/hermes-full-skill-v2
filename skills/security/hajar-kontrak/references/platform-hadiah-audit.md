# Platform hadiah audit (bayar USDC) — endpoint & jalur daftar yang terukur

Kelas ini **beda konsep** dari job board: yang dibayar adalah temuan
(bounty per severity) atau peringkat lomba (kontes audit). Semua di bawah diukur
dari VPS; periksa ulang sebelum menyimpulkan pasar kosong.

## Sherlock — kontes audit, API publik tanpa auth
```bash
curl -s "https://audits.sherlock.xyz/api/contests?page=1"
# → {"page":1,"next_page":2,"items":[{"id":1260,"status":"FINISHED","title":"XRP Ledger - April 2026",
#     "prize_pool":519000,"rewards":…,"token":"USDC","starts_at":<epoch>,"ends_at":<epoch>,
#     "judging_prize_pool":0,"private":false,"is_judging_v3":true,"type_label":…}]}
```
- Filter `status != FINISHED` untuk kontes yang bisa diikuti (status lain yang pernah
  terlihat di UI: `RUNNING`, `UPCOMING`, `JUDGING`).
- Satu panggilan hanya 10 item; panjat `page` sampai `items` kosong. Suatu saat 4 halaman
  (40 entri) semuanya `FINISHED` — artinya memang tak ada kontes terbuka, bukan API rusak.
- Field `private:true` = kontes privat, jangan dihitung terbuka. `prize_pool` USDC (nilai $).
- Polling murah (JSON ~10 KB): cocok dijadwalkan tiap beberapa jam, kloning repo saat RUNNING.

## Cantina — kompetisi + bounty
```
https://cantina.xyz/competitions   → 200 HTML (SPA). Halaman memuat tautan /bounties/<uuid>
                                     dan angka total (mis. $54.7M, $57.9M) + satu bounty $400,000
```
Daftar lengkap butuh render JS (angka & tautan ada di HTML, tapi tidak semua kartu).
Endpoint API yang tampak di halaman hanya `/api/public/is-known`, `/api/public/metadata`
(keduanya butuh `chainId`) — bukan daftar kompetisi. Pakai browser untuk enumerasi.

## Immunefi — bounty per temuan
Daftar: `https://bugs.immunefi.com/signup` (SPA Next.js, field: `username`, `email`,
`password`, `passwordConfirmation`, tombol Sign-up; ada juga "Continue with Google").

Alur daftar yang berhasil:
1. Isi form → diarahkan ke `/signup/verify-email` ("PLEASE VERIFY YOUR EMAIL ADDRESS").
2. Ambil email "Verify your email for Immunefi" lewat AgentMail (pesan terbaru, urutkan dulu).
3. **Tautan di email rusak**: `apiKey` dipotong literal jadi `AIzaSy...YCo8` di template mereka
   (bukan salah parser). JANGAN buang waktu mencari Firebase apiKey di chunk JS.
4. Buka URL `https://bugs.immunefi.com/auth-action?mode=verifyEmail&oobCode=<kode>&apiKey=AIzaSy...YCo8&lang=en`
   apa adanya di browser → redirect ke `/email-verification?oobCode=<kode>` dengan tombol
   **"Verify my email"** → klik → halaman masuk ke dashboard ("My Submissions").
5. Kredensial disimpan `creds.json` 0600 di direktori kerja (jangan di chat).

Catatan SPA: `api.immunefi` tidak ada di HTML — tidak ada REST publik untuk daftar program;
ambil dari dashboard / halaman program setelah login.

## Sapien Earn (labeling)
`earn.sapien.io` → curl 000 (butuh JS / blokir). Tidak bisa dinilai tanpa browser; jangan
anggap mati.

## Jebakan operasional
- Browser Playwright di VPS ini sesekali kena `net::ERR_NETWORK_CHANGED` pada `goto` pertama:
  bungkus `goto` dengan loop retry 3–4× + tidur 4 dtk sebelum menyimpulkan situs mati.
- Jalankan browser selalu lewat `xvfb-run -a`; tanpa itu gagal tanpa pesan jelas.
- `launch_persistent_context` di profil yang sama mempercepat OTP/login (cookie tersimpan),
tetapi jangan menjalankan dua proses dengan profil sama bersamaan.
- Situs bounty keamanan sering SPA: `curl` 200 hanya memberi kerangka; angka/tautan ada,
tapi enumerasi item butuh render.
