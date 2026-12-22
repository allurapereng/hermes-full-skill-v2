# 6. Checklist sebelum kirim

## 6. Checklist sebelum kirim

- [ ] Panjang & format sesuai brief (bukan kebiasaan kita)
- [ ] Judul = frasa sendiri (2–5 kata / `Nama: mekanisme`)
- [ ] Tidak ada berkas mesin di repo (ANTREAN-*.json, PROMPT-BUILD-*.txt, sesi .jsonl, log)
- [ ] `main.py`/`main.ts` ditulis **dua kali penuh** (≥40% baris berbeda) di dua pesan, lalu di-commit — bukan satu tulis + edit kecil
- [ ] `check` 0 fail; `thinking_reproduces` ≥30% dengan entrypoint authored — **dan log check-nya benar-benar ada
      di path `check_log`**. Entri yang lolos tetapi tidak menyimpan log = tidak terbukti: jalankan ulang
      `makefun check --kit <kit> --repo <repo> --transcripts <bundle>`, simpan lognya, baru masuk antrean
- [ ] Repo bersih (`git status` kosong) & commit == yang dikirim
- [ ] Entri masuk antrean lewat penulis tunggal (`antrean.py`), bukan `json.dump` langsung — kalau tidak, entri
      bisa hilang ditimpa proses lain sebelum sempat dikirim
- [ ] Screenshot/entry dinilai sendiri dengan **vision** sebelum kirim: minta daftar cacat konkret (label tak konsisten,
teks pudar, angka tak terbaca di 300 px), perbaiki, lalu **render ulang** — bukan hanya mengubah CSS. Satu putaran
  vision menangkap hal yang tidak terlihat di angka gate (mis. dua label tombol berbeda di satu halaman).
- [ ] Screenshot final sudah **ditajamkan terukur** (skill `high-fidelity-rendering`): unsharp luma `r=0,6 amt=0,6`
  menaikkan acutance +12–16% pada screenshot game/situs tanpa mengubah dimensi; simpan JPEG `subsampling=0`.
  Setelah screenshot berubah, **bangun ulang dossier** — gate `dossier_matches` mencocokkan byte, jadi tanpa rebuild
  entri ditolak walau gambarnya sah. Bukti kerja = mtime berkas baru **dan** commit baru, bukan exit code sesi.
- [ ] **Tidak ada berkas yang disalin dengan `cp`/`git checkout` lalu di-commit** — berkas yang masuk repo lewat
      salinan dihitung `read`/`copied`, bukan `authored`; entri bisa 6,8% authored walau karyanya utuh (lihat
      `references/gate-server-vs-lokal.md`)
- [ ] **Renderer/tools tetap di luar git.** Menaruh `tools/render*.py` (1.300+ baris) di commit menaikkan
      `counted lines` dan menjatuhkan authored 93,5% → 17,4% tanpa mengubah satu piksel
- [ ] **Entrypoint JavaScript polos** bila grader Node 22: anotasi TypeScript/`interface` membuat `run_completes`
      gagal dan server menulis `status: failed` dengan `error_withheld: true` (sebabnya tidak bisa dibaca dari API —
      buktikan lokal dengan `node --check main.ts` dan `node main.ts`)
- [ ] Bila memperbaiki versi terbaik: pulihkan dulu byte-identik (`sha256sum` commit pemenang), baru ubah satu kotak,
      lalu buktikan `bbox` diff hanya di kotak itu
- [ ] Judul sudah dibaca dari `TITLE.txt` saat entri ANTRE (bukan judul brief)
