## Bootstrap sesuai kebutuhan

Kemampuan MCP yang diandalkan skill ini bisa dipasang lewat sistem bootstrap terpadu. Registrasi
klien MCP harus memilih target secara eksplisit; default-nya tidak menulis konfigurasi global klien
mana pun.

### Batas kemampuan otomasi

| Kemampuan | Didaftarkan otomatis | Cara | Catatan |
|-----------|----------------------|------|---------|
| jshookmcp | ya | npm-mcp (npx) | daftarkan setelah memilih Claude / Codex / Both |
| anything-analyzer | ya | local-http-mcp | service bisa dijalankan otomatis; registrasi klien harus dipilih |
| Node.js | ya | winget | dependensi runtime |

### Cara bootstrap

```powershell
# Pasang dan daftarkan jshookmcp; Codex bisa diganti Claude atau Both
powershell -File "<skill-root>\scripts\bootstrap-reverse.ps1" -Capability @('jshookmcp') -McpHostTarget Codex

# Daftarkan dan jalankan anything-analyzer
powershell -File "<skill-root>\scripts\bootstrap-reverse.ps1" -Capability @('anything-analyzer') -StartServices -McpHostTarget Codex
```

### Hal yang perlu diperhatikan

- Setelah didaftarkan, `jshookmcp` tetap harus **diaktifkan** di klien AI agar bisa dipanggil.
- Tanpa `-McpHostTarget`, bootstrap hanya memasang/menyiapkan kemampuan dan mengembalikan
  `registration-required`; konfigurasi Claude/Codex tidak diubah.
- `anything-analyzer` butuh pnpm dan source proyek; bootstrap akan clone dan memasang dependensi.
- Bila Node.js belum ada, bootstrap memasang Node.js 22 lewat winget.

## Cek sebelum menyatakan selesai (wajib)

- [ ] Semua langkah alur dijalankan, bukan hanya dibaca?
- [ ] Tool path yang dipakai nyata (sesuai `tool-index`)?
- [ ] Bukti bisa direproduksi (perintah/skrip/tangkapan layar/laporan)?
- [ ] Checklist yang diminta aturan sudah ditulis balik?
