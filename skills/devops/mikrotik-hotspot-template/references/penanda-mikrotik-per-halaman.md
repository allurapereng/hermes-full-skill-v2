# Penanda MikroTik & fungsi JS per halaman (wajib dipertahankan)

Template hotspot memakai penanda `$(…)` yang diisi router saat halaman disajikan. Jangan "merapikan",
menghapus, atau mengganti namanya saat merombak tampilan — halaman akan tampil kosong/salah isi di router.

## Penanda per halaman

| Halaman | Penanda |
|---|---|
| `login.html` | `$(chap-id)` `$(chap-challenge)` `$(link-login-only)` `$(link-orig)` `$(link-orig-esc)` `$(username)` `$(mac)` `$(mac-esc)` `$(error)` `$(error-orig)` + `$(if …)` `$(else)` `$(endif)` |
| `status.html` | `$(username)` `$(ip)` `$(uptime)` `$(session-time-left)` `$(bytes-in-nice)` `$(bytes-out-nice)` `$(link-logout)` `$(link-advert)` `$(refresh-timeout-secs)` |
| `logout.html` | `$(username)` `$(ip)` `$(mac)` `$(uptime)` `$(session-time-left)` `$(bytes-in-nice)` `$(bytes-out-nice)` `$(remain-bytes-out)` `$(refresh-timeout)` `$(link-login)` `$(link-logout)` `$(link-advert)` |
| `alogin.html` | `$(link-status)` `$(link-redirect)` (redirect otomatis, `<meta http-equiv="refresh">`) |
| `error.html` | `$(error)` `$(link-login)` |
| `radvert.html` | `$(link-orig)` `$(link-redirect)` |
| `redirect.html` | `$(link-redirect)` (+ `$(if http-status == 302)` / `$(if http-header == "Location")`) |
| `rlogin.html` | `$(link-login-only)` `$(link-redirect)` `$(hostname)` `$(location-id)` `$(location-name)` |
| `paket.html` `rumah.html` `faq.html` `support.html` `aktivasi.html` `ex*.html` | tidak ada (statis) |

## Kontrak yang tidak boleh rusak

- **Form login CHAP**: form `sendin` (`action="$(link-login-only)"`, hidden `username`, `password`, `dst`,
  `popup`) + form `login` yang `onSubmit="return doLogin()"`, dan `js/md5.js` (fungsi `hexMD5`). Kalau salah satu
  hilang, pelanggan bertipe CHAP tidak bisa login meski tampilannya bagus.
- **Penamaan form**: `document.sendin.*` dan `document.login.*` dirujuk oleh JS inline — jangan ganti `name`.
- **Blok error → halaman khusus**: JS di `login.html` memetakan `$(error)` ke `expired.html`,
  `exaktif.html`, `exnotfound.html`, `exterpakai.html`, `exkuota.html`. Saat merombak, pertahankan pemetaannya
  (atau pindahkan ke CSS/JS baru tanpa mengubah tujuan tiap kasus).
- **Form/aksi hotspot lain**: autentikasi `$(link-login-only)`, status `$(link-status)`, keluar `$(link-logout)`,
  iklan `$(link-advert)`.

## Fungsi JS inline yang biasanya sudah cukup (tanpa pustaka)

- `logout.html`: `openLogout()`, `openLogin()`, `readablizeBytes()` (dipakai untuk `$(remain-bytes-out)`),
  `openAdvert()`/`focusAdvert()` di dalam `$(if advert-pending == 'yes')`.
- `alogin.html`: `startClock()` (membuka jendela status lalu redirect).
- Aturan praktis: sebelum membuang jQuery/Bootstrap, `grep` dulu `<script` inline di semua halaman — kalau semua
  yang dipanggil sudah didefinisikan lokal, pustaka memang aman dibuang.

## Sintaks penanda yang harus didukung perombakan/uji

- `$(if syarat)` … `$(else)` … `$(endif)` — **bisa bertumpuk**; hanya parser berbasis tumpukan yang aman.
- `$(elif syarat)` muncul di beberapa halaman (mis. `logout.html`, `$(elif refresh-timeout)`) — parser harus
  memperlakukannya sebagai cabang lanjutan, bukan tag biasa.
- Perbandingan memakai tanda kutip di dalam syarat: `$(if blocked == 'yes')`, `$(if http-header == "Location")`.

## Halaman sistem

- `lv/` dan `xml/` adalah varian login/WISPr untuk mode tertentu; keduanya hanya merujuk `/md5.js`.
  Jangan dirombak strukturnya, cukup pastikan berkas yang dirujuk (`md5.js`) tetap ada.
- `errors1.txt` / `errors.txt` adalah berkas teks bantu template — bukan halaman.
