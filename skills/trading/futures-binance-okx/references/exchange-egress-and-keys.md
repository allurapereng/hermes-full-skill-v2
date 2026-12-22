# Egress bursa & kunci API — diagnosa berlapis

Dipakai saat kunci bursa tidak bisa diverifikasi atau order live ditolak. Aturannya: **bedakan blokir di pintu
(451/403/WAF) dari penolakan setelah autentikasi (JSON `-2015`)**. Hanya yang kedua berbicara tentang kunci.

## 1. Probe per host, tanpa kunci
```
curl -s -o /dev/null -m 6 -w '%{http_code}' https://<host>/<ping-path>
```
Sapu SEMUA host yang mungkin, karena tiap host bisa punya perlakuan berbeda:
`api.binance.com`, `api1..api4`, `api-gcp`, `fapi`, `fapi1..fapi3`, `dapi`, `testnet.binancefuture.com`.

| Kode | Arti | Tindakan |
|---|---|---|
| `200` | host hidup | lanjut uji bertanda tangan (jangan berhenti di sini) |
| `451` | blokir geo/ASN di sisi bursa | kunci TIDAK terbukti salah; butuh IP region lain |
| `403` + HTML | WAF / bot management | ganti egress; exit ini mati untuk endpoint signed |
| `302` ke halaman web | host itu bukan API | jangan dihitung endpoint |
| `000` | relay/proxy mati | deploy ulang atau ganti jalur |

## 2. Uji bertanda tangan
```
q   = urlencode({timestamp: ms, recvWindow: 5000, ...param})
sig = HMAC_SHA256(secret, q)
GET <base><path>?<q>&signature=<sig>   header: X-MBX-APIKEY: <key>
```
Artikan jawaban:
- `200` + data akun → **TERVERIFIKASI** (tandai `permissions_checked=true`).
- `-1021` jam meleset · `-1022` tanda tangan salah → masalah waktu/penandatanganan, bukan kebijakan.
- `-2019` margin kurang → kunci BENAR (sudah lolos autentikasi).
- `-2015` → kunci/IP/izin ditolak, **dan pesannya memuat `request ip: <ip>`**. Catat IP itu.

## 3. Merotasi egress untuk verifikasi (diagnostik, BUKAN eksekusi)
Tor bisa dipakai membuktikan kunci sah saat region asal diblokir:
```
tor --SocksPort 9052 --ControlPort 9053 --CookieAuthentication 0 --DataDirectory /root/tor-binance-data
# NEWNYM via control port: AUTHENTICATE lalu SIGNAL NEWNYM
curl -s -K - ...   # baris konfigurasi: socks5-hostname = "127.0.0.1:9052"
```
Alur rotasi yang benar (maks ~20 putaran, jeda 3–4 dtk):
1. ping host → bukan `200`? NEWNYM, ulang.
2. ping `200`? **langsung** kirim request bertanda tangan.
3. balasan HTML / `403` / `451`? exit itu diblokir WAF → NEWNYM, ulang.
4. balasan JSON (baik `200` maupun `-2015`)? berhenti — inilah titik bicara kunci.

**Tor/proxy hanya untuk verifikasi dan diagnosa. JANGAN untuk mengeksekusi order**: exit berganti tiap rotasi, latensi
1–3 dtk, dan exit bisa diblokir kapan saja — SL yang bergantung pada jalur itu = risiko nyata. Eksekusi butuh IP tetap
dari region yang diterima bursa.

## 3b. Sematkan exit (pin) saat bursa memakai whitelist IP
Bursa yang memblokir region sering tetap mengizinkan **satu IP** lewat whitelist. Exit acak tidak akan pernah cocok
dengan IP itu, jadi jangan berharap rotasi menemukannya — **kunci exit-nya**:
1. Ambil IP pemanggil dari pesan `-2015` (`request ip: <ip>`) dan minta operator memasukkannya ke whitelist.
2. Cari relay Tor untuk IP itu di Onionoo:
   `curl -s "https://onionoo.torproject.org/details?search=<ip>"` → `relays[0].fingerprint` (plus `country`, `flags`).
3. Jalankan tor dengan exit dipaku:
   ```
   tor --SocksPort 9052 --ControlPort 9053 --CookieAuthentication 0 \
       --DataDirectory /root/tor-binance-data \
       --ExitNodes <FINGERPRINT> --StrictNodes 1
   ```
4. Buktikan IP-nya benar sebelum uji kunci: `curl -s --socks5-hostname 127.0.0.1:9052 https://api.ipify.org`
   harus sama dengan IP yang di-whitelist.
5. Baru uji bertanda tangan. Dengan exit dipaku, `NEWNYM` tidak mengubah IP, sehingga jalur ini stabil untuk
   **verifikasi dan order bernominal kecil** — tapi tetap catat latensi dan risiko exit mati.

Jalankan tor di bawah PM2 (`pm2 start tor --name tor-binance -- <flag>`) supaya jalur verifikasi hidup lintas sesi.
Bila port sudah dipakai instance lama, matikan PID-nya dulu — `pm2 restart` tidak bisa mengambil alih port yang
masih dipegang proses lain.

## 3c. Uji order tanpa uang
`POST /fapi/v1/order/test` memvalidasi seluruh jalur order (tanda tangan, presisi, filter) **tanpa** menyentuh order
book dan **tanpa** butuh saldo. Pakai ini sebelum mode live:
- Presisi diambil dari `exchangeInfo`: `tickSize` (harga), `stepSize`/`minQty` (qty), `minNotional`. **Truncate**, bukan round.
- Kirim limit jauh dari pasar (mis. `harga × 0,90`) supaya uji tidak pernah terisi bila endpoint salah tipe.
- Uji juga SL: `STOP_MARKET` + `stopPrice` + `workingType=MARK_PRICE` + `priceProtect=true`.
- Arti jawaban: `200` = jalur order siap · `-1021` jam meleset (perbaiki dulu) ·
  **`-4109` "account is inactive" = akun USDⓈ-M Futures belum diaktifkan** (perjanjian futures + transfer ke dompet
  Futures). Ini beda dari saldo 0 dan beda dari kunci salah — jangan salah menyalahkan kode.
- `-1021` disembuhkan dengan offset waktu server, bukan dengan memperbesar `recvWindow` saja: ambil
  `GET /fapi/v1/time` sekali, simpan `offset = serverTime − now_ms`, lalu `timestamp = now_ms + offset`; `recvWindow` 10.000.


## 4. Menyimpan kunci tanpa membocorkannya
- Tulis ke `state/api_keys.json` mode `0600`; jangan pernah mencetak nilainya kembali ke chat/log.
- Buktikan identitas dengan sidik jari: `sha256(key)[:12]` — cukup untuk memastikan yang disimpan = yang dikirim.
- Header kunci dikirim lewat stdin (`curl -K -`), bukan argumen CLI.
- Pola wizard yang benar (dijalankan OPERATOR di terminal, bukan chat): `getpass` → uji baca-saja → tampilkan saldo/izin/fee
  → baru simpan. Rahasia tidak pernah lewat percakapan.
- Kunci produksi di testnet selalu dijawab `-2015`; testnet memvalidasi alur order, bukan kredensial.
- Status yang boleh dilaporkan hanya: `TERVERIFIKASI` (dijawab data akun) · `BELUM TERVERIFIKASI` (451/403/timeout) ·
  `DITOLAK` (`-2015` dari host API sah). Selama belum TERVERIFIKASI, tombol `UANG ASLI` wajib menampilkan sebabnya dan
  engine tidak boleh mengirim order.
