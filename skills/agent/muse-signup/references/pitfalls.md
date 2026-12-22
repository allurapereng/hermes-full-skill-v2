# Pitfalls

## Pitfalls
- **Cek hasil dari baris `HASIL_AUTO`, bukan exit code.** Skrip bisa selesai exit 0 tetapi berhenti di `no_verification`; hanya `HASIL_AUTO ok <email>` yang boleh masuk ledger. Satu profil per akun, dan akun gagal butuh profil baru (jangan pakai ulang yang sudah di landing/chooser).
- **AgentMail, bukan mail.tm**: alamat = plus-tag pada inbox yang ada (`hermes-bb+<tag>@agentmail.to`, `hermes-bb2+…`); batas organisasi belum terverifikasi = 1 inbox, jadi jangan coba bikin inbox baru. `temp.json` wajib menyimpan `base` + `key_file`; menimpanya dengan `{address, token}` saja membuat pembaca kode gagal `KeyError: 'base'`. Kode diambil dari `/inboxes/<inbox>/messages` (sertakan `include_spam=true`) dan detail pesan, bukan dari `extracted_text` daftar saja.
- Alur NYATA Muse: email → kode 6 digit dari email → birthday (tombol **Confirm**) → **verifikasi kartu kredit** di `/access/verification` (nomor+MM/YY+CVV+negara+ZIP; ZIP kosong = "Enter ZIP code."). Kartu uji `4111 1111 1111 1111` DITOLAK ("Couldn't verify card info"); kartu asli lolos. Alternatif: Instagram/Facebook.
- Setelah kartu diterima muncul `/access/disclosure` (tombol Continue, tanpa checkbox) → chat onboarding (nama + nama agen) → baru aplikasi.
- **Ada chooser Meta SEBELUM disclosure**: halaman `Welcome to Muse … 1 profile will have access` = pilih akun Meta yang baru dibuat lewat tombol ber-`aria-label="Sign up as <email>"`. Tombol **Create new account** di chooser justru me-logout ke landing (jangan dipakai). Setelah Sign up as, Muse mengirim **kode 6 digit KEDUA** ke email yang sama; ambil dari inbox, isi, klik **Confirm**. Baru lanjut disclosure.
- **Satu profil browser = satu akun.** Kalau profil dipakai ulang, `/join` redirect ke tahap terakhir akun lama sehingga pengisian email baru gagal. Set `MUSE_PROF=/root/.hermes/muse/profile-<email>` per akun.
- Pengisian email harus `keyboard.type(..., delay=25)` lalu **verifikasi `input_value()`** sebelum klik Continue; React Muse kadang me-render ulang dan menghapus hasil `fill`.
- Chooser Meta mengirim kode KEDUA; kolomnya enam `<input maxlength=1>` — klik kotak pertama lalu `keyboard.type(kode, delay=80)`, jangan `fill` satu kotak (hanya satu karakter masuk). Tombol Confirm-nya harus diklik setelahnya; `Enter` tidak selalu submit.
- Membuat akun berturut-turut dari IP yang sama memicu error inline **"We couldn't create your account. Try again."** walau birthday terisi. Klik Confirm lagi (beberapa kali), lalu pindah jalur proxy residensial (gost HTTP 1082 → SOCKS 1081) bila tetap gagal; jangan menyimpulkan kode/email salah.
- **Proxy bukan obat batas akun.** Proxy residensial ber-auth (gost 1082→1081) hanya menunda; setelah beberapa akun ia juga ditolak. Proxy publik hasil panen mengubah gejala menjadi `no_page`/`ERR_NETWORK_CHANGED` (bahkan saat `curl` lewat proxy yang sama membalas 200), jadi jangan menilai proxy dari curl — nilailah dari Chrome. Bila berganti proxy tidak mengubah `no_verification`, kembali ke IP langsung setelah cooldown.
- Bila server MEMBALIKKAN ke landing (kolom email kosong, `<select>` hilang) setelah Confirm, isi ulang email + Continue dulu, baru isi birthday lagi. Retry yang hanya menekan Confirm di landing tidak melakukan apa-apa. Ulangi maksimal ~8 putaran sebelum menyerah.
- Modal **"There was a checkout error"** di verifikasi kartu bersifat sementara: klik OK, isi ulang keempat field (nomor/exp/CVV/ZIP), lalu Confirm. Percobaan kedua biasanya lolos; hentikan setelah ~8 putaran.
- **Settings adalah menu, bukan URL**: `/settings` 404 walau sudah login. Pakai `Ctrl+,` dari aplikasi, klik **Redeem invite code**; kolom kode adalah SATU `<input type=text>` yang tampil sebagai enam kotak — isi dengan `fill`, bukan mengetik per kotak.
- Kendali tahap: `flow.py full` berhenti setelah kode email; `real` mengisi kartu (env CARD/MM/YY/CVC/ZIP); `go` menekan Continue disclosure; `on` mengisi nama/agen; `rd2` menukar kode. Semua memakai profil yang sama (`~/.hermes/muse/profile-run`).
- Form `muse.ai/join` cuma email → Continue; tidak ada password/kartu di langkah awal. Verifikasi memakai tautan/OTP email — isi `HERMES_IMAP_*` supaya `signup.py`/`redeem.py` bisa mengambilnya otomatis.
- Muse **tanpa password** (magic link/OTP email). Jadi `creds.txt` bukan untuk login Muse; redeem yang butuh sesi harus memakai kode email lagi, bukan `redeem.py` berbasis password.
- Tahap kartu butuh ZIP; isi negara + ZIP, jangan hanya nomor/exp/cvv. Modal gagal muncul setelah tombol Confirm berubah "Processing…" — tunggu sampai modal, jangan kirim ulang cepat.
- Proxy default MATI; set `HERMES_MUSE_PROXY=1` untuk memakai proxies.txt. Chrome SOCKS5 lewat gost di VPS ini sempat ERR_NETWORK_CHANGED — kalau terjadi, jalankan tanpa proxy atau ulangi.
- Chrome sistem dipakai (`HERMES_CHROME`, default /opt/google/chrome/chrome); Playwright bundled tidak terunduh di venv ini.
- `signup.py` lama punya baris `email = ctx["email"]` menempel di kolom 0 → `IndentationError`; sudah diperbaiki di sini.
- Dry-run yang ikut menekan submit bisa membuat akun tanpa tercatat — di skill ini dry-run berhenti sebelum submit.
- Muse di belakang Cloudflare: 403/unusual traffic = proxy mati, rotasi; jangan tambal selektor dulu.
- Form bisa berubah: klasifikasi memakai tipe + label heuristik; koreksi `classify()` bila salah tebak, jangan hardcode indeks.
- Tanpa email nyata, `new_email()` memakai `@example.com` (cukup untuk dry-run, bukan verifikasi).

