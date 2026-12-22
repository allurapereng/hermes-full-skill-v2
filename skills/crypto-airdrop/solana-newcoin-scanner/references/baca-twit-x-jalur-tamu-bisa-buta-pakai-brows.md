# Baca twit X: jalur tamu bisa BUTA — pakai browser sungguhan

## Baca twit X: jalur tamu bisa BUTA — pakai browser sungguhan

`app/x_api.py` (guest token + GraphQL) mengembalikan **0 twit** untuk sebagian
akun (`TimelineTerminateTimeline`) — bukan karena CA tidak ada, tapi karena X
menutup timeline untuk tamu. Menyimpulkan "pemilik palsu" dari situ = fitnah,
dan koin asli ikut dicap silang.

`app/x_browser.py` (Chromium headless + CDP, port 9333) membaca profil yang
sama lewat JS. Terbukti: @ClakAgent -> `CA - <mint>` terbaca, sementara API tamu
0 twit. Aturan pakainya:

- **UA WAJIB Chrome biasa.** UA headless ditolak X (`Access to x.com was denied
  HTTP ERROR 403`). Set `--user-agent=` DAN `Network.setUserAgentOverride`.
- Chromium Hermes di `/root/.hermes/tools/chromium-1208/chrome-linux64/chrome`
  butuh lib sistem: `libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0
  libatspi2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1
  libxfixes3 libxrandr2 libxext6 libgbm1 libasound2 libpango-1.0-0 libcairo2`.
- **Satu Chrome PER PROSES**, bukan satu Chrome bersama: port acak (9300–9800)
  + `--user-data-dir` khusus port itu. Dua proses yang menumpang satu Chrome
  saling membajak tab — pembacaan mengembalikan halaman koin LAIN, CA tidak
  ketemu, akun asli dicap palsu. Di dalam satu proses tetap pakai gembok +
  `acquire(timeout=7)`: kalau sibuk, kembalikan **None (tak terbaca)** dan
  biarkan pemantau mengulang — jangan menahan pekerja koin berdetik-detik.
- **Pagar halaman**: sesudah `Page.navigate`, baca `location.href` dan pastikan
  benar-benar memuat handle yang diminta; kalau tidak -> kembalikan `""`
  (= tak terbaca). Tanpa pagar ini, navigasi gagal tampak seperti "CA tidak ada
  di twit".
- Hasil per-handle disimpan 120s (60s untuk hasil kosong).
- Cara menguji jalur ini: panggil 3x berturut-turut **sambil scanner jalan**.
  Jawaban berubah-ubah antar panggilan = ada tabrakan Chrome, bukan data X.
- "Posts are protected" -> **None**, BUKAN False. Hanya timeline yang benar-
  benar terbaca dan tidak memuat mint yang boleh jadi False.

