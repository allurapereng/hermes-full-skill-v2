# Arahan belijual v4 (BELUM dibangun — jangan dianggap jadi)

Permintaan bos ku yang masih terbuka untuk `/belijual` v4: lebih cepat, akurat,
dan efisien; entry beli LEBIH AWAL (jangan menunggu terlalu lama sampai momen
hilang); analisa candle lebih cepat; winrate naik. Basis ilmu: seluruh analisa
v1–v3 + best-practice yang sudah tervalidasi di skill ini.

State saat arahan dibuat:
- Hanya kandidat `/analisa` (naik-saja, disaring hemat token) + `/dexpaid`
  (audi ≥ 5, ≤ 1 jam) yang jadi acuan belijual — dua sumber, digabung per mint.
- Saklar per-panel di /setingan mengendalikan analisa/dexpaid/belijual;
  tembak tetap `bot_on=0` sampai diperintahkan.
- Kandidat peningkatan yang konsisten dengan pola terbukti di skill ini:
  pra-saring sebelum panggilan hulu, candle 30 dtk dari `hidup` (bukan API
  pihak ketiga), momentum pendek (`naik_pendek`) sebagai syarat beli, dan
  sinyal BELI SEKARANG sebagai satu-satunya pemicu tembak.

Jangan menuliskan langkah eksekusi v4 di sini sebelum polanya TERUJI — catat
hasil terukur di referensi yang sama setelah dibangun.
