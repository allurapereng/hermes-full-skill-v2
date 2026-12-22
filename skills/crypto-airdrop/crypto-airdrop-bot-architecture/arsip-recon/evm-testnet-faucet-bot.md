# EVM Testnet Faucet Bot (multi-wallet, tanpa login)

Kelas: farming faucet testnet EVM — cukup `address` untuk klaim, tidak ada auth/OTP/captcha.
Contoh sejenis: Zenith (`explorer.testnet.*` / `rpc.testnet.*`, chain 936485), pool faucet testnet lain.

## 1. Riset dulu — jangan bangun bot sebelum baca endpoint status

```bash
curl -s https://<faucet-host>/api/faucet            # GET status, tanpa auth
curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"address":"0x<40 hex>"}' https://<faucet-host>/api/faucet
curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}' https://<rpc>
```

Dari GET status baca SEMUA field: `enabled`, jumlah token per klaim, `cooldownMinutes`, `minIntervalSeconds`.
**Cooldown harus diambil dari API, jangan di-hardcode** — server bisa mengubahnya kapan saja.

Sisir teks error untuk menentukan jenis limit (ini menentukan perlu proxy atau tidak):

| Kalimat error | Jenis limit | Implikasi |
|---|---|---|
| `once per N seconds across all users` | **global** (se-semua user) | klaim harus diserialisasi; tambah jeda antar request, proxy tidak membantu |
| `already claimed` / `cooldown` / `nextClaimAt` | per-address | normal: jadwalkan ulang address itu saja |
| menyebut `ip` / `proxy` / `rate limit` | per-IP | **ini satu-satunya alasan pasang proxy** |
| `enabled:false` / 400-403 permanen | terminal | hentikan proses, jangan di-retry |

## 2. Pilih mode proxy: STICKY, bukan rotasi

Untuk faucet, `1 address = 1 IP tetap` (sticky) — konsisten dari klaim pertama sampai terakhir dan tidak mencurigakan; rotasi tiap request membuat 1 wallet terlihat berpindah-pindah IP dalam hitungan menit.
Kebutuhan: `jumlah_address ÷ (klaim_per_proxy_per_interval)` → 10–20 proxy cukup untuk ±100 address dengan interval 30 menit.
Sebagian besar bot faucet memang dibangun sticky + failover (ganti IP hanya saat rusak/429), jadi ikuti desain botnya, jangan dipaksa jadi rotasi.

## 3. Arsitektur bot

- Klaim = `GET status` → `POST {address}`. **Private key tidak pernah dikirim, tidak ada signing, tidak butuh gas** — server yang mengirim transaksi. Artinya private key hanya diperlukan kalau wallet itu mau dipakai transaksi lain.
- File wallet: `{mnemonic, privateKey, address}` per entri, disimpan berdampingan (format asli bot, jangan di-strip) + `address.txt` untuk daftar klaim. `chmod 600` untuk file berisi key.
- **Jadwal per-address dipersist ke disk** (`next_attempt_at`) sehingga restart tidak me-reset cooldown dan tidak memicu klaim dobel. Verifikasi file ini ada sebelum lapor bot "siap jalan".
- Klasifikasi error: permanen → berhenti total; cooldown → jadwalkan dari respons server; 429 tak dikenal → backoff pendek (detik), bukan cooldown panjang.
- File bot yang hanya menjalankan `main()` saat di-`import` sebagai modul aman dipakai untuk proof script/unit test tanpa memicu loop klaim.

## 4. Verifikasi (WAJIB sebelum lapor sukses)

`200 {"ok":true}` BUKAN bukti. Wajib:

1. `eth_getBalance` address itu **sebelum dan sesudah** klaim → delta harus sejumlah token per klaim.
2. `eth_getTransactionReceipt` pada tx hash → `status` harus `0x1`.
3. Kalau balik `200 ok:true` tapi saldo masih 0: tunggu beberapa detik dan baca ulang (lag RPC / belum ke-mine) sebelum menyimpulkan gagal.

Verifikasi wallet generator: turunkan ulang address dari `privateKey` DAN dari `mnemonic` — keduanya harus identik 100% (bukti mnemonic nyambung, bukan tempelan).

## 5. Dari CLI menu ke PM2

Bot faucet biasanya CLI interaktif (`Pilih > `). Untuk jalan terus di PM2: lihat skill `pm2-bot-ecosystem` → bagian "Bot interaktif (menu/readline) di bawah PM2" (wrapper pipe, stdin dijaga terbuka, input berjenjang dengan jeda).

## 6. Pitfall log yang menyesatkan

Bot sering mencetak pesan jeda yang dihitung dari `minimum` internal (mis. "jeda 3 menit") padahal jadwal yang benar-benar ditulis ke state memakai `retryAfter` dari server (detik). **Percayai `next_attempt_at` di state file, bukan teks log.**

## 7. Patch "agresif" untuk 429 busy (pola terbukti)

`429 busy` ("dispenses at most once per N seconds across all users") = limit GLOBAL, bukan kesalahan address → **jangan dijadwalkan ulang 180 detik**, itu bikin kalah rebutan sama user manual.

- `GET /api/faucet` balas 429 busy → cukup jeda `max(5, retryAfter)+2` detik. JANGAN masuk jalur "IP rate limit" (cooldown proxy 3 menit + global pause) — hanya 429 yang menyebut ip/proxy yang boleh hukum proxy.
- `POST` balas 429 busy → **spam address yang SAMA** di loop: tunggu retryAfter server (floor 5 detik) + buffer, tembak lagi, maksimal N kali (env `ZENITH_BUSY_RETRY`, default 5), baru pindah address. Masih busy setelah itu → backoff pendek (fallback 10 detik, bukan 180).
- Label log harus menampilkan detik apa adanya (kalau <60 detik tampil "N detik"), jangan dibulatkan jadi menit.
- Bukti: unit test hitung jumlah POST (1 awal + N spam) dan assert jadwal <60 detik.

## 8. Proxy TIDAK PERNAH dibuang (pola wajib multi-proxy bot)

Operator: "retry sampai 3x abis itu ganti tapi tetep wallet adress yang sama, gak ada istilah dibuang proxynya". Desain yang benar:

- Handler gagal → **jangan hapus baris dari proxy.txt**. Gagal → `recordFailure()` hitung in-memory; <3x → retry proxy yang sama; 3x → `blockedUntil = now + 120s` (block memori, file utuh, balik muter lagi) — address tetap sama, cuma proxynya digeser.
- Jangan ada auto-restore dari master file — pola "hapus lalu pulihkan" itu rumit dan terbukti makan baris (file 100 → 96 baris kena bot lama sebelum restart).
- `refresh()` aman terhadap block memori asal `claimTimes` sudah ada (baris 134: `if (claimTimes.has) continue`) — cek ini sebelum yakin block gak ke-reset tiap rute.
- Unit test WAJIB assert isi file **identik** setelah skenario gagal (bukti "tidak dibuang"), bukan assert baris berkurang.
- Dashboard hitung total proxy baca **proxy.txt asli**, jangan cuma dari file quota (yang cuma keisi saat ada rate limit → tampil "0/tanpa proxy" padahal file penuh).

## 9. Kalau jalur proxy mati, buktikan DIRECT sebelum nyalahi kode

Gejala: semua request gagal (`gagal N/3`) tapi NOL yang sampe server — cuma timeout. Diagnosa 3 langkah (jangan lompat ke patch kode):

1. `GET` target **direct** dari VPS (tanpa proxy): 200 → IP gak diblok.
2. `POST` direct: 429 busy/retryAfter → **request SAMPAI server** — masalah 100% di jalur proxy, bukan IP/host.
3. `curl -x proxy -v`: `Connection timed out` = port proxy ketutup dari VPS (provider/geo) — TIDAK bisa difix dari kode.

Solusi: paksa mode direct via env yang dibaca di constructor pool (`ZENITH_MODE=direct` → `this.mode='direct'`), file proxy TETAP utuh, hapus env = balik mode. Kenapa menang: slot rebutan (mis. 1 klaim/5 detik global) — tembakan yang SAMPAI lebih penting dari jumlah proxy. Jangan buang proxy & jangan tambah logic rumit kalau akarnya cuma connectivity.

## 10. Dashboard jangan ngarep file yang bot gak pernah tulis

Cek dulu bentuk state asli sebelum bangun dashboard: bot ini nulis **1 file per address** (`<addr>.json` → `next_attempt_at`), bukan `status.json` agregat. Jejak klaim sukses ditulis terpisah (`claims.jsonl` JSONL: at/address/tx) supaya dashboard punya `claimed` + `tx` tanpa parsing log. Log panel harus baca log PM2 asli (`~/.pm2/logs/<nama>-out.log`) — folder `logs/claim.log` sering tidak pernah dibuat bot. Filter entri teknis (`__version`, `__global`) dari file quota proxy sebelum ditampilkan sebagai daftar proxy.


## 11. History JSON — bot restart langsung pinter (tanpa nebak dari log)

Sebelum restart/rombak bot yang lagi jalan: **wajib ekspor history.json dulu** dari `claims.jsonl` + state files (`~/.cache/zenith-faucet/`). Pola:

- `HISTORY_FILE` di folder yang sama; `loadHistory()` saat boot (`runClaims`) → ringkas di log: "History dibaca: X sudah pernah claim, Y belum".
- Kalau state file sebuah address hilang tapi history punya `next_attempt_at` → jadwal diambil dari history (fallback; state file tetap sumber utama).
- Tiap klaim sukses → `noteClaimInHistory()` update in-memory + tulis file (write temp lalu `rename` = atomik, mode 0600) → restart berikutnya langsung tau siapa yang udah menang + tx terakhir.
- Ekspor snapshot bisa jalan paralel (baca doang) tanpa nyentuh proses yang jalan — gak perlu matiin bot dulu.
- `claims.jsonl` tetap sumber utama (append-only); history.json = snapshot gabungan buat boot cepat + dashboard.

## 12. Debug "proxy gak tembus": cek PORT OUTBOUND VPS dulu (penyebab nyata)

Kasus nyata: semua proxy port 3129 timeout dari VPS padahal proxy hidup di PC operator. Diagnosa urut:

1. TCP test port umum sebagai kontrol: `1.1.1.1:443` HIDUP → outbound normal.
2. TCP test port masalah ke IP BUKAN proxy: `1.1.1.1:3129` + `8.8.8.8:3129` TIMEOUT → **bukan proxy/provider, VPS nge-block port itu**.
3. Cek `iptables -L OUTPUT` + `ufw status verbose` → kalau `default outgoing allow` & chain reject kosong → block-nya di level provider (UpCloud firewall), gak kelihatan dari dalam.
4. Pindanya ke kesimpulan praktis: tes port lain (25/53/1080/3128/8443 = DROP; **80/443/8080 = HIDUP**) → outbound di-whitelist cuma port web.
5. **Solusi**: pakai proxy yang listen di port 80/443/8080 → TCP hidup + `GET /api/faucet` 200 + `POST` 429 (sampai server) = jalur proxy VALID. Port 3129 tidak akan pernah tembus dari VPS ini.

Pola umum: kalau satu port keluar di-block global, jangan debug proxy satu-satu — test port ke IP acak dulu (1 proxy vs 15 proxy sama aja hasilnya kalau block-nya per-port).

## 13. Menang API ≠ uang di chain; diagnosa "wallet gak pernah menang"

- `claims.jsonl` cuma nyimpan respon API (`ok:true` + tx hash). Faucet testnet bisa balikin tx hash yang **belum/bahkan tidak pernah dibroadcast**: `eth_getTransactionReceipt` → `null` = hash janji (antrean server), `status 0x1` = settled. Sebelum lapor "N token menang", cek receipt SEMUA tx dalam satu batch — bukan cuma 1 sampel.
- **Selisih "total klaim vs total saldi dashboard" itu NORMAL kalau ada tx tertunda/belum dibroadcast** — dashboard = jumlah `eth_getBalance` (cache beberapa menit), claims = janji server. Jelaskan mekanismenya ke operator; jangan buru-buru "fix" dashboard atau diagnose bug di kode bot.
- Query RPC dari server: kalau Python `urllib` kena HTTP 403 (Cloudflare error 1010 = diblokir berdasarkan signature browser) tapi `fetch` Node 200 → pakai Node/ethers atau set UA browser. Jangan simpulkan "RPC mati" dari satu bahasa pemrograman.
- Diagnosa "wallet X gak pernah menang" (jangan lanjut ke patch/reorder sebelum 4 langkah ini kelar):
  1. State file `next_attempt_at` format-nya **string ISO** (`2026-…Z`), BUKAN ms — parse pakai `datetime.fromisoformat`/`Date`, jangan dibagi 1000.
  2. Log bot memotong address jadi `0x`+6+`…`+6 → grep pakai **8 karakter pertama** address (`0x` + 6 hex), bukan potongan 14.
  3. Hitung tembakan vs menang dari log (`busy` vs `✓`) → win rate. Kalau slot global rebutan (1/5 detik antar semua user), rate ~1% per tembakan itu normal dan menangnya tersebar random (lotre), bukan urut indeks.
  4. Wajib buktikan address itu ke-dicoba N kali sebelum menyebut "dilewatin" — baru tawarkan solusi (reorder belum-pernah-menang / tembak paralel) sebagai USULAN yang menunggu izin operator.
