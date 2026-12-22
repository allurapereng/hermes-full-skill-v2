# Pitfall yang mahal

## Pitfall yang mahal

- **Pemulihan tanpa filter kebijakan membengkakkan state.** Detektor "item hilang dari log" akan menghidupkan
  kembali item yang **sengaja** dipindah ke cadangan (mis. item murah yang kuotanya dialihkan ke item besar).
  Satu siklus repair pernah mengembalikan 14 item sekaligus dan membalik keputusan bisnis. Filter wajib:
  berkas arsip/cadangan, ambang nilai, dan pola nama yang memang kelas murah.
- **Jangan pakai pencocokan kata kunci longgar saat menghentikan/menghapus proses.** Kata seperti `scan`
  atau `sol` bisa menabrak proses produksi milik operator. Pakai daftar nama eksplisit.
- **Jangan pakai `pkill -f` / `pgrep -f`** untuk mematikan proses dari skrip: pola itu pernah memutus shell
  lain yang sedang bekerja. Simpan PID atau pakai manajer proses.
- **Status proses bukan bukti kerja.** Mesin bisa `online` sambil hanya mencetak `Permission denied`
  (skrip belum `chmod +x`) atau mengulang loop kosong. Bukti = entri log baru pada periode berjalan.
- **`0` bukan "kosong"** saat membaca hasil pemeriksaan: `x or 1` mengubah `0` (sehat) menjadi gagal.
  Pakai default eksplisit atau cek `is None`.
- **Auto-heal bisa membatalkan penahanan yang disengaja.** "Restart mesin pipeline yang stopped" adalah aksi
  aman sampai ada alasan menahan satu mesin (mis. menahan pengirim antrean agar kuota tidak habis sebelum
  kiriman bernilai besar). Karena di satu host biasanya ada **lebih dari satu watchdog** (mis. `self_repair`
  dan `jaga_mesin`), penanda tunggal hanya berguna kalau **setiap** watchdog menghormatinya:
  `if nama == "<mesin>" and os.path.exists("<penanda>"): continue` di semua watchdog, matikan mesinnya, lalu
  **verifikasi dengan menunggu satu siklus penuh** — kalau ia hidup lagi, masih ada watchdog yang belum dipatch.
  Gejala yang menipu: `pm2 list` menunjukkan stopped tepat setelah dimatikan, lalu online lagi beberapa menit
  kemudian tanpa ada yang menyentuhnya secara manual.
- **Penanda stop yang dihapus watchdog sendiri = penanda mati.** Pola `rm -f <penanda>` di awal skrip penjaga
  (termasuk penjaga yang jalan sebagai `systemd` timer 60 detik) membuat setiap penahanan dibatalkan dalam satu
  menit, dan skrip penjaga bisa **ditimpa ulang versi lamanya**. Sebelum menyalahkan systemd, `grep -n` semua
  skrip penjaga untuk nama penanda, cek `mtime`-nya, dan pastikan ubahan bertahan: `chattr +i` pada penanda
  **dan** pada skrip penjaga (lepas dengan `chattr -i` sebelum menyunting).
- **`systemctl mask` gagal bila unit adalah berkas biasa** di `/etc/systemd/system` (`Failed to mask unit: File …
  already exists`) — mask hanya membuat symlink ke `/dev/null` sehingga tidak bisa menimpa reguler file. Jalan
  yang bekerja: drop-in `ConditionPathExists=!/path/penanda` di `<unit>.service.d/`, bukan hanya andalkan penanda.
  **`ConditionPathNotExists=` diam-diam diabaikan** (unit tetap start, `ConditionResult=yes`); bentuk yang benar
  adalah `ConditionPathExists=!<path>`, dan buktinya `start` → `inactive` + `ConditionResult=no`.
- **Matikan juga timernya**, bukan cuma service-nya (`systemctl stop|disable <x>.timer`), lalu buktikan dengan
  dua siklus penuh: proses 0, penanda utuh, dan `systemctl start` tetap tidak melahirkan proses.
- **`pkill -f` dari dalam perintah yang cmdline-nya memuat pola itu** ikut membunuh shell pemanggil (exit `-15`);
  ambil PID dengan `ps -eo pid,args | grep '[p]ola' | awk '{print $1}'` lalu `kill $PID`.
- **Health score jangan hanya dari state runtime**: setelah proses restart, state kosong dan skor terlihat
  100% padahal ada riwayat. Hitung juga dari ledger (baris berstatus LOCKED/RESOLVED).

