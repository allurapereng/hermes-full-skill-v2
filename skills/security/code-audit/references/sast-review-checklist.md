# Checklist Review SAST (ringkas)

- [ ] Daftar semua entry point input eksternal
- [ ] Cakupan middleware autentikasi/otorisasi
- [ ] ID multi-tenant diikat ke sesi (bukan dari request)
- [ ] Deserialisasi tidak aman (`pickle`, `yaml.load`, native object)
- [ ] SSRF: allowlist host/protokol, metadata cloud
- [ ] Penyimpanan kunci/token (hardcoded, env, secret manager)
- [ ] Upload: path, ekstensi, ukuran, penyimpanan di luar webroot
- [ ] Eksekusi berbahaya (`exec`, `system`, `Runtime.exec`, template injection)
- [ ] Setiap kandidat diverifikasi manual: reachable? ada auth? ada sanitasi?
