# Uji terkendali: TDD dan uji webapp

## TDD

**Hukum besi:** tanpa melihat tes gagal, tes belum terbukti menguji hal yang benar. Pengecualian
(prototipe sekali pakai, kode generate, config) hanya bila disetujui pengguna.

1. Tulis satu tes untuk satu perilaku, nama jelas, kode nyata (mock hanya bila tak terhindarkan).
2. Jalankan: harus **gagal karena fitur belum ada**, bukan karena salah ketik — baca pesannya.
3. Kode minimal sampai lulus; jalankan seluruh suite, keluaran harus bersih dari peringatan.
4. Rapikan (duplikasi, nama, helper) dengan tes tetap hijau; ulangi.

Ceklis: perilaku berubah + jalur gagal berkonsekuensi punya tes · sensitivitas regresi dibuktikan
(mutasi kecil membuat tes merah) · tiap tes gagal untuk alasan yang diharapkan · kode yang ditulis minimal.


## Uji webapp

```bash
python3 scripts/with_server.py --server "npm run dev" --port 5173 -- python3 aksi.py
python3 scripts/with_server.py --server "cd backend && python3 app.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 -- python3 aksi.py
```

- Statis: baca HTML langsung untuk selector. Dinamis: jalankan server lewat helper (kelola siklus hidup,
  banyak server), lalu `sync_playwright()`.
- Pola recon-dulu: navigasi + tunggu kondisi siap → tangkap screenshot/DOM → pilih selector dari keadaan
  terender → baru beraksi. Selector deskriptif (`text=`, `role=`, id) dan `wait_for_selector`.
- Tutup browser di akhir; tangkap `console` saat mendiagnosis kegagalan.
## Jebakan

- `sleep` tetap menggantikan tunggu kondisi; server lambat membuat tes palsu merah.
- Mock berlebihan sampai perilaku asli hilang: tes lulus, aplikasi rusak.
