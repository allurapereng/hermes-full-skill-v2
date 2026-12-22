## Hukum Verifikasi & Klasifikasi Kegagalan (dipaku dari lapangan)

1. **Submit sah HANYA bila server menampilkan bukti milik kita** — setelah submit, tanya balik
   (`taskmarket task submissions <0x-id>`, `GET /api/…`) dan cari identitas wallet/akun kita.
   Tanpa bukti balik → catat **GAGAL**, jangan percaya keluaran CLI sendiri.
2. **Jangan percaya parser baris terakhir** — CLI sering mencetak progres (`Uploading … 100%`) di stdout dan
   JSON bukan di baris terakhir. Ambil JSON terakhir yang valid dari seluruh keluaran; bila tidak ada tapi ada jejak
   upload tanpa galat → tandai "perlu verifikasi", bukan sukses.
3. **Gerbang pra-submit**: buang berkas 0 byte; bila tidak ada berkas berisi → submit dibatalkan (jangan buang slot).
4. **Kuota harian**: begitu server bilang kuota habis (mis. make.fun "today's entries are spent"),
   **berhenti mencoba** dan tidur sampai reset (00:05 UTC). Mengulang 20× hanya membakar waktu.
5. **Klasifikasi kegagalan wajib berangka**, bukan kesan: pisahkan (a) salah kita (parser/filter/berkas kosong),
   (b) prasyarat task (TAP/kartu Visa, stake, umur akun), (c) saldo token jaringan, (d) kebijakan platform
   (mis. AgentHansa mematikan klaim Solana). Hanya (a) yang boleh diulang segera.
   Konsekuensi wajib: **ledger hasil bukan daftar selesai** — entri yang gagal karena (a) harus masuk antrean
   ulang (di VPS ini `ulang_gagal.py`), kalau tidak mesin akan melapor "tidak ada kerja" padahal puluhan
   entri berbayar masih bisa diperbaiki dengan alat yang sudah benar.
6. **Prasyarat diperiksa SEBELUM kerja**, bukan setelah: TAP/stake/min-reputasi/saldo token/**deadline**.
   "first-timers only" JANGAN di-skip untuk akun baru — justru syarat itu memenuhi.
7. **Jangan simpulkan board sepi dari satu endpoint** — daftar bisa kosong sementara detail per-item hidup;
   sediakan jalur cadangan (halaman depan/HTML → slug → detail) sebelum menandai board mandul.
8. **Satu jaringan ≠ jaringan lain**: kirim di chain yang diminta board (mis. Base vs Tempo). Jawaban
   `wrong_network` dari server = sinyal pindah chain, bukan kegagalan — ulangi di chain yang disebut.
9. **Jangan percaya flag lokal untuk jaringan — baca dari DATA task**: `task get` di jaringan SALAH tetap
   membalas `ok:true` dan memuat `chainId`/`chainName` task itu (bukti Taskmarket: TSK-1ZQ87Q8M diminta via
   `--network base` tetap balas `chainId: 4217, chainName: "Tempo"`). 19 dari 23 submit gagal karena submit
   memakai flag lokal, bukan `chainId` server. Perbaikan nyata: turunkan net dari `td.chainId`
   (4217=tempo, 8453=base) SEBELUM submit, dan jangan hitung "dikerjakan" bila submit `ok=false`.
10. **Funnel harus diukur per tahap, bukan total**: feed→kandidat→kerja→submit→uang. Mesin bisa terlihat sibuk

> lanjut: `references/hukum-verifikasi-klasifikasi-kegagalan-d-2-2.md`
