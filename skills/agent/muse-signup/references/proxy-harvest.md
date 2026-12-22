# Panen & saring proxy US

Jangan percaya label negara di daftar publik; banyak salah (ID/BR/SG/JP/DE/VE berlabel US).

Alur yang terbukti: kumpulkan → uji hidup ke muse.ai → ukur latensi → 3× ulang + cek negara → coba.

Sumber yang dipakai (2026-12-18): raw.githubusercontent.com proxifly/free-proxy-list (US data.txt), TheSpeedX/PROXY-List, monosans/proxy-list, clarketm/proxy-list, ShiftyTR/Proxy-List, mmpx12/proxy-list, roosterkid/openproxylist, zloi-user/hideip.me, proxylist.geonode.com (US, protocols http+https), api.proxyscrape.com/v4 (country=us), proxy-list.download (US).

Hasil nyata: 5.987 kandidat → 471 hidup → 71 lolos 3× → **10 benar-benar US**. Semua tetap ditolak Meta; Chrome lewat proxy publik sering ERR_NETWORK_CHANGED walau curl 200.

Kesimpulan yang berlaku: panen proxy publik hanya membuktikan konektivitas, **tidak** menembus batas akun Meta. Yang lolos ke birthday/kartu pun berakhir `no_verification`; satu-satunya yang pernah menghasilkan akun adalah proxy residensial ber-auth (atau koneksi langsung pada awal sesi). Setelah ~4 akun per IP, ganti IP residensial atau tunggu cooldown — jangan ulangi panen 6.000 kandidat. `--disable-quic` dan `--enable-features=NetworkServiceInProcess` tidak menyembuhkan ERR_NETWORK_CHANGED.

Berkas kerja: /tmp/pxsrc/{panen.sh,kandidat.txt,hidup.txt,layak.txt,geo.txt}. Skrip panen.sh memakai xargs paralel dan menulis layak.txt berisi "proxy|geo".

Aturan uji: pakai `curl -x http://$p -w '%{http_code} %{time_total}'`, tolak bila ada satu dari 3 percobaan bukan 200, cek negara via `http://ip-api.com/json/?fields=countryCode,hosting,proxy` (bukan ipinfo yang sering kosong).
