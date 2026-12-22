## Pitfalls (mahal kalau dilewatkan)

- `ThreadingHTTPServer` default `request_queue_size = 5` → burst 100+ koneksi baru direset
  (`ConnectionResetError: [Errno 104]`). Set `request_queue_size = 512` dan `daemon_threads = True`;
  sesudah itu burst 200 = 0 galat.
- **Jangan** mematikan server dengan pencarian pola (`ps | grep server.py` lalu kill): pola itu juga ada di cmdline
  perintah yang menjalankan kill, sehingga shell ikut terbunuh (exit -15). Matikan lewat PID eksplisit.
- `import urllib.parse` di DALAM fungsi membuat `urllib` lokal dan merusak `urllib.request` di fungsi yang sama
  (`UnboundLocalError`). Semua impor di kepala berkas.
- Handler `protocol_version = 'HTTP/1.1'` wajib mengirim `Content-Length`; kalau tidak, klien keep-alive menggantung.
- Jangan cache respons ber-`error` (hanya cache bila ada `result`), dan jangan cache `eth_getLogs` dengan rentang
  blok besar terlalu lama — data bisa basi saat reorg.
- Timeout hulu 8 dtk + satu percobaan ulang di hulu yang sama (koneksi mati) sebelum pindah hulu.

