# 6. Gate & jebakan

## 6. Gate & jebakan

- `thinking_reproduces` ≥30%: bangun game di dalam sesi yang cwd-nya repo, lalu bundle **SEMUA** sesi dengan
  `cwd` repo itu (`select id from sessions where cwd='...'` → ulangi `--session-id`), bukan hanya sesi terakhir.
  Bukti: 1 sesi (547 KB) ditolak `failed thinking_reproduces`; 4 sesi (1,42 MB) lolos di percobaan pertama.
- Kit harus ≥ level server (`this kit copy is level N and the site is at level M`) — unduh ulang sebelum bundle.
- `submit --commit` butuh sha **40 karakter penuh**; sha pendek ditolak sebelum apa pun dikirim.
- **Satu cover harus memuat SEMUA elemen kriteria #1 sekaligus** (pandangan chase/kokpit, objek terlihat,
  terrain berpenanda, target/landasan di depan, HUD angka). Kalau satu elemen tidak tampak di cover, juri membaca
  game sebagai tidak lengkap — itu kelas kegagalan yang sama dengan "cockpit tanpa pesawat".
- `thinking_revised`: entrypoint ditulis **dua kali penuh** (≥40% baris berbeda).
- Blind rounds: tidak ada rank sampai cutoff; jangan kirim versi setengah jadi sebagai entri terakhir.
- Screenshot diganti SETELAH build terakhir, lalu jalankan `main.ts` lagi (dossier memuat screenshot).
- Node di VPS ini sering exit 134 (abort) setelah menulis hasil — verifikasi dari berkas, bukan exit code.
- **Buktikan game bisa dimainkan dengan autoplayer headless, bukan dengan klaim.** Tulis `tools/playtest.py`
  (Playwright + Chrome `/opt/google/chrome/chrome`) yang memutar game sampai end screen dan mencetak jarak/skor/
  jumlah stage/`pageerror`. Angka itu yang dilaporkan (mis. "ESCAPED 1.072 m, 3 stage, skor 6.715, 0 page error");
  "sudah dicoba" tanpa angka tidak diterima sebagai bukti. Mekanik khusus (mis. farmer menyudutkan) diuji
  terpisah dan hasilnya dicetak (`slipCount`, `stagger`, bonus).
- **`tools/selfcheck.py` sebelum submit**: 3–4 screenshot (format/dimensi/≤256 KiB), `dossier.json` dibangun dua
  kali dan **byte-identik**, jumlah entri `game/` dan total byte, tidak ada referensi `http` di `game/src`.
  Jalankan dan tempel baris `all checks passed` ke laporan; jangan mengandalkan ingatan.
- **Setiap perubahan fisika/tuning wajib diikuti autoplayer SEMUA misi, bukan satu.** Menambah thrust, mengubah
  gesekan, atau menambah aturan seperti `OFF THE STRIP` bisa membuat misi lama mustahil tanpa satu error pun:
  terukur satu misi yang sebelumnya lolos berubah `CAUGHT — AIRFRAME LOST` di 160 m. Gate bentuk (mis. "2 ESCAPED
  + 1 CAUGHT") tetap lolos karena misi lain menutupinya, jadi gate itu **bukan** bukti tidak ada regresi.
  Bandingkan hasil per misi dengan versi sebelumnya dan cetak tabelnya; regresi yang tidak bisa cepat diperbaiki
  dilaporkan apa adanya ke operator, jangan disembunyikan di judul/commit.
- **`flight_check.py`/`fx_check.py` yang butuh server lokal akan gagal seolah game rusak** bila server statis
  belum jalan. Nyalakan dulu (`python3 -m http.server <port> --directory game`) lalu matikan lewat PID, bukan `pkill -f`.

