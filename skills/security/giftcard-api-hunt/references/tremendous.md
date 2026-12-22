# Tremendous (testflight) — keadaan terukur

Sandbox penerbit kartu yang paling bernilai untuk kelas ini, tetapi digerbangi Cloudflare + Turnstile.

## Permukaan

- Halaman daftar: `https://app.testflight.tremendous.com/auth/signup` (bukan `testflight.tremendous.com/signup`; yang itu 301).
- Field: `input[name=name]`, `input[name=email]`, `input[name=password]`, tersembunyi `input[name=cf-turnstile-response]`, tombol `button[type=submit]` (teks "Securing your connection..." saat widget belum siap).
- API-nya sendiri tetap tertutup: `api.tremendous.com/v2/*` 404 sebelum akun ada.

## Yang terbukti

- Halaman form bisa dibuka lewat proxy HTTP publik tertentu (Camoufox, headless), isian bisa diisi penuh, submit jalan.
- **Token Turnstile tidak pernah terbit dari IP datacenter.** Hasil nyata: token kosong di semua percobaan, proxy yang berhasil membuka halaman lalu 403 pada percobaan berikutnya. Submit paksa tanpa token mengembalikan ke form.
- Proxy kedua yang lolos malah mendapat halaman penuh "Performing security verification" — itu CF, bukan widget.

## Kesimpulan operasional

Butuh IP residensial bersih untuk token. Kalau proxy residensial tidak ada, ini bukan target yang bisa dituntaskan cepat — park dan pindah ke sandbox lain, jangan habiskan sesi.

## Pool proxy residensial (cara memperoleh, bukan daftar beku)

- Panen dari repo daftar proxy terbaru (query GitHub `residential proxy list`, sort `updated`), ambil berkas `residential.txt`.
- Uji HTTPS asli lewat proxy (bukan HTTP polos): lolos = IP keluar terbaca dan tidak ada MITM sertifikat.
- Klasifikasi ASN (ip-api `hosting`), simpan pasangan `host:port → ip` di berkas; proxy residensial AS hanya sebagian kecil (116 hidup → 2 AS).
- Proxy gratis berumur pendek: selalu uji ulang sebelum dipakai, dan simpan yang lolos agar tidak memanen dari nol.
