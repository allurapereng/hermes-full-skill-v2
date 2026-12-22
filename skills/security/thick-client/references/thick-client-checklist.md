# Checklist thick client

## Sebelum mulai
- [ ] Installer/versi build sama dengan target; hash installer dicatat.
- [ ] Akun uji di tiap level (user, admin, service); backend dalam scope.
- [ ] Snapshot VM/rollback disiapkan.

## Lokal
- [ ] Sisa install/uninstall dan permission direktori.
- [ ] Autostart, service, scheduled task yang berjalan dengan hak tinggi.
- [ ] Penyimpanan kredensial: DPAPI, Keychain, atau teks polos.
- [ ] Config/log/SQLite lokal berisi rahasia?
- [ ] `LoadLibrary` tanpa path penuh; direktori bisa ditulis user?
- [ ] Named pipe/local socket: DACL dan siapa yang bisa connect.
- [ ] Port lokal bind ke `0.0.0.0` (bukan `127.0.0.1`)?

## Jaringan & update
- [ ] Proxy terpasang; TLS pinning diuji dengan Frida di lab.
- [ ] Endpoint tersembunyi/debug ditemukan dari string/kode.
- [ ] Update URL + verifikasi signature.
- [ ] Paket update bisa dimodifikasi atau di-downgrade?

## Pelaporan
- [ ] Temuan memuat bukti (path, command, output) dan dampak.
- [ ] Kredensial asli diredaksi; langkah cleanup dicatat.
