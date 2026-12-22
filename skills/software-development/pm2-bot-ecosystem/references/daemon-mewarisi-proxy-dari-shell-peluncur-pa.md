# Daemon mewarisi proxy dari shell peluncur: panggilan keluar gagal tanpa suara

## Daemon mewarisi proxy dari shell peluncur: panggilan keluar gagal tanpa suara

PM2 menyimpan environment proses saat **start pertama**. Kalau shell itu punya `HTTP_PROXY`/`HTTPS_PROXY`
(mis. sisa sesi yang memakai proxy/Tor), semua proses di bawah daemon itu lahir dengan proxy tersebut dan
seluruh panggilan keluar mereka — RPC, API, Telegram — lewat proxy itu. Gejalanya menipu: skrip yang sama
berjalan mulus di terminal, tetapi di bawah PM2 log-nya penuh `HTTP Error 403: Forbidden`, `semua RPC gagal`,
atau loop mengembalikan nihil; `pm2 restart` tidak menolong karena proxy diwarisi ulang dari daemon.

**Obat: jangan andalkan environment — bersihkan dari dalam skrip.** Setiap skrip panjang yang memanggil
jaringan lewat `urllib`/`requests` wajib membuang variabel proxy dan memakai opener tanpa proxy:

```python
import os, urllib.request
for _v in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
    os.environ.pop(_v, None)
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
# semua panggilan memakai _OPENER.open(...), bukan urllib.request.urlopen(...)
```

Alat verifikasi cepat: jalankan skrip yang sama (a) di terminal biasa dan (b) di bawah PM2, lalu bandingkan
baris log pertamanya. Bila terminal sukses dan PM2 gagal dengan 403/“semua gagal”, itu warisan environment,
bukan kode atau endpoint yang rusak. Untuk kasus ini perintah yang **terbukti** adalah menambal skrip (di atas)
lalu memuat ulang proses per PID (`kill <PID>`, PM2 autorestart), karena `pm2 restart` saja tidak mengganti env
yang sudah terlanjur terpasang di daemon.

