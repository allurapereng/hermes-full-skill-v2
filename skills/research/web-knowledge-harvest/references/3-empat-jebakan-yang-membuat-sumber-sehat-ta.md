## 3. Empat jebakan yang membuat sumber sehat tampak mati

1. **Redirect tidak diikuti.** arXiv `http://` → 301, blogspot → 302, ToB → 301.
   Tanpa follow-redirect: tiga sumber sehat dilaporkan "0 item". ini penyebab
   paling sering salah simpul "feed mati".
2. **UA default diblokir.** CISA: `curl` tanpa UA = 403; dengan UA Chrome = 200.
3. **Cookie/Sesi.** Exploit-DB membalas 500 pada permintaan pertama (Sucuri +
   Laravel) lalu memberi cookie; butuh cookie jar, dan tetap dibatasi bila
   diulang cepat.
4. **Throttle menyamar sebagai error.** Exploit-DB membalas
   `{"message": "Server Error"}` (33 byte) saat dibatasi — itu **bukan** server
   rusak. Jeda 4–5 detik cukup untuk beberapa permintaan, tetapi setelah ~6
   permintaan cepat batasnya menetap beberapa menit. Kembali lagi nanti; jangan
   ganti UA/IP (itu menyalahkan alat, bukan sumber).

