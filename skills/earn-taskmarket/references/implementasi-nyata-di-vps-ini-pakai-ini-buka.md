## Implementasi nyata di VPS ini (pakai ini, bukan scraping browser)

- Mesin: `/root/taskmarket/tm_loop.py` (PM2 `tm-loop`) — sumber task = `task list` **+ `PRIORITAS.json` (feed agregat)**;
  gerbang berurutan sebelum sesi agen: **jaringan dari `chainId` server → deadline ≥10 menit → bukan TAP → ada berkas isi**;
  `net_dari_task()` menurunkan net dari `chainId`; `submit_auto_net()` memindahkan jaringan saat `wrong_network`;
  `verifikasi_submit()` menyatakan sah hanya bila server menampilkan SUB-ref milik wallet kita; `pilih_berkas()`
  mengirim maksimum 8 deliverable; `pulihkan()` mengirim ulang sesi tertinggal saat mesin restart
- Gerbang kualitas & pengiriman terkendali: `/root/taskmarket/gerbang_kualitas.py` (dipanggil sebelum submit) ·
  `submit_ulang.py` (kirim ulang yang gagal salah jaringan / 429) · `kirim_terencana.py` (PM2 `kirim-terencana`,
  1 submit/30 menit, saklar `KIRIM-STOP`)
- Funnel: setiap hasil submit dicatat ke `/root/taskmarket/gagal-submit.jsonl` (`ref`, `net`, `ok`, `sebab`)
  supaya "dikerjakan" tidak dihitung sebagai hasil; audit per tahap ada di `/root/ladang/FUNNEL-AUDIT-*.md`
- State: `/root/taskmarket/tm_state.json` (per `jaringan:id`), log `/root/taskmarket/tm.log`
- Brief & hasil per task: `/root/taskmarket/kerja/<net>-<ref>/` (+ `BRIEF.md`, `ANSWER.md`, `build.log`)
- Halaman publik untuk deliverable yang menuntut link: skill `here-now` (publish.sh)
- Pantau saldo: `/root/ladang/pantau_uang.py` · pelajaran otomatis: `/root/ladang/ilmu_otomatis.py`
