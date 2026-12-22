# Bounty engagement X (repost/quote/like) — makefun-x-reposts-*

Kelas bounty: hadiah dibagi ke **top 50**, skor murni dari engagement X `2×repost + 2×quote + 1×like`
dari post kita sendiri. Entri = daftar alamat post, bukan kode. Kolam pesertanya sering masih 0 saat baru
buka → peluang terbaik justru di sini, bukan di bounty $5 dengan 4.000 pesaing.

## Yang wajib dipenuhi (dibaca dari RULES tiap slug, jangan diasumsikan)

- Post kita semua dari **satu akun X publik** (tidak diproteksi), bukan akun make.fun.
- Tiap post **quote** atau **balas langsung** ke **post pool berbeda**; balasan ke balasan orang lain,
  repost polos, atau post yang cuma menautkan/menyebut tanpa alamat sendiri = **ditolak**.
- Kata-kata post itu sendiri wajib memuat **make.fun** (link ke domain make.fun atau ditulis) **atau** tag
  `@makefunai`, **plus** play code `makefun-<tiga kata>` milik akun make.fun kita.
- Maksimum **15 post**, satu per post pool; urutan tidak penting, tapi post pool yang sudah dipakai post lain
  dalam daftar kita tidak boleh dipakai dua kali.
- **Akun pertama yang menamai sebuah post memegangnya** → makin cepat masuk, makin aman.
- Larangan platform tetap: **satu akun make.fun per orang**. Akun X baru sah; akun make.fun kedua tidak.

## Pool post

Pool = semua post `@makefunai` dengan id ≥ floor yang disebut RULES (id X naik monoton). Post yang dibuat
make.fun **selama jendela** langsung masuk pool. Ambil isi satu post lewat FxTwitter:
`https://api.fxtwitter.com/makefunai/status/<id>` → `tweet.text`, `author.screen_name`, `replying_to`.
Post make.fun yang `replying_to=makefunai` tetap pool (thread), jadi sah dijawab.
Endpoint timeline publik (`cdn.syndication.twimg.com/timeline/profile`) mengembalikan kosong — daftar id
harus dikumpulkan dari kit/RULES atau dari X langsung, jangan berharap timeline gratis.

## Format entri

Repo root memuat `POSTS.json` **hanya** berbentuk list:

```json
{"posts": ["https://x.com/<handle>/status/<id>"]}
```

`{"url": ...}` untuk satu post **ditolak**. `main.ts` (Node 22, stdlib) cuma menyalin `POSTS.json` ke
`/output/POSTS.json`; uji di luar grader dengan
`MAKEFUN_BOT_DIR=repo-x MAKEFUN_OUTPUT_DIR=out node main.ts`.

## Posting tanpa API key X

Halaman intent paling tahan perubahan UI:
`https://x.com/intent/post?in_reply_to=<pool_id>&text=<urlencoded teks>` → klik
`[data-testid="tweetButtonInline"], [data-testid="tweetButton"]`. Balasan langsung sudah memenuhi syarat
(quote tidak wajib), jadi seluruh rangkaian bisa dikerjakan dengan satu pola URL.

**Kirim bisa gagal tanpa error.** Kalau setelah klik URL masih `x.com/intent/...`, naikkan tekanan:
klik → `Control+Enter` → JS click dengan `aria-disabled='false'` + `removeAttribute('disabled')`, lalu terima
bila URL berubah **atau** `[data-testid="toast"]` muncul. Tiga percobaan itu, lalu lewati post tersebut.

**`Whoops! You already said that.` = post itu SUDAH terkirim** (penjaga duplikat X), bukan kegagalan.
Jangan ulangi — cari URL-nya. Konsekuensi lain: isi tiap post wajib berbeda; mengirim teks identik ke post pool
lain akan ditolak X. Pakai beberapa kerangka kalimat yang bervariasi.

**Menemukan URL post kita.** Profil default **menyembunyikan balasan** — membuka `/x.com/<handle>` hanya
menampilkan post utama sehingga balasan yang baru dibuat tampak "tidak terkirim". Buka
`https://x.com/<handle>/with_replies` dan cocokkan teks artikel dengan teks yang kita kirim. Kalau masih tidak
ketemu (mis. belum termuat di halaman), pakai pencarian langsung:
`https://x.com/search?q=from%3A<handle>%20%22<frasa khas>%22&f=live` → ambil `/status/<id>` pertama.

**Verifikasi sesi sebelum menembak:** buka `x.com/home` dan baca `a[data-testid="AppTabBar_Profile_Link"]`
untuk mendapatkan handle. Kalau URL berisi `login`, berhenti dan pulihkan sesi dulu.

Alur aman: **uji dulu** (isi teks, screenshot, jangan tekan Post) → posting semua → ambil URL → tulis
`POSTS.json` → check make.fun → masuk antrean lewat `antrean.py`.

## Browser untuk X (Camoufox)

- `Camoufox(..., window=(1440, 1000))`; argumen `viewport=` **melempar** `TypeError: BrowserType.launch() got an
  unexpected keyword argument 'viewport'`.
- Pola yang benar: `with Camoufox(headless=True, humanize=True, locale="en-US", window=(1440,1000)) as browser:`
  lalu `page = browser.new_page()` dan `page.context.add_cookies([...])` sebelum navigasi pertama.
- `cwd` tidak dipakai untuk sesi X; sesi datang dari cookie, jadi skrip bisa dijalankan dari mana saja.
- Simpan hasil `context.storage_state()` 0600 sebagai cadangan; cookie mentah tetap yang dipakai untuk suntik.

## Kredensial X — jangan pernah lewat chat

Cookie `auth_token` (40 hex) + `ct0` (160 hex) cukup untuk menyuntik sesi ke profil browser; sandi tidak perlu.
Dua jalur yang diterima: wizard di VPS yang operator jalankan sendiri (`python3 x_login.py --auto`, sandi via
`getpass`) atau wizard tempel-cookie tersembunyi (`python3 x_cookies.py`, simpan 0600, langsung verifikasi
`x.com/home`). Sesudah kampanye: cabut sesi lain dari Settings → Security.

## Skor & pantauan

`score = 2×retweets + 2×quotes + likes`, dibaca house lewat FxTwitter saat deadline. `--cek` membaca hitungan
sekarang untuk melihat mana post yang perlu didorong; views dan replies tidak menambah skor. Post harus tetap
hidup dan publik sampai hasil keluar — post yang dihapus/diproteksi = 0 dan entri bisa gugur seluruhnya.
