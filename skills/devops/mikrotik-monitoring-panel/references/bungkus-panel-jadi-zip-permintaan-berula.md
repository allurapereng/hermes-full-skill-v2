## Bungkus panel jadi zip (permintaan berulang operator)

Buat langsung dengan `python3` + modul `zipfile` in-process dari folder panel ke `/root/<nama>.zip` — satu
langkah, tanpa `cp` antar folder dan tanpa menghapus berkas sementara (rantai shell `&&` maupun hapus rekursif
`find -exec rm -rf` ditolak oleh penjaga host ini, jadi merakit arsip langsung dari sumber adalah jalannya).
Wajib skip: `.venv`, `__pycache__`, folder uji, berkas `*bak-*`, dan dotfiles. Lapor jumlah berkas +
ukuran KB, dan sebut di chat cara pakainya (stdlib murni, `python3 server.py`, isi API lewat ⚙).

### Dua jenis arsip, dua isi berbeda

| tujuan | `data/` | catatan |
|---|---|---|
| **cadangan / pindah VPS** | ikut, atau tidak sama sekali | kalau ikut, arsip memuat sandi router — simpan 0600, jangan dibagikan |
| **paket untuk hosting lain** | HANYA template `data/CONTOH-*` | tanpa template panel tidak bisa dijalankan penerima dan dia harus menebak nama field |

**Nama field setelan dibaca dari berkas hidup, jangan ditebak.** Kunci sebenarnya pada panel ini: `host`, `port`,
`user`, **`sandi`**, `tls`, `interval_detik`, `ether_pilihan`, `judul` — bukan `password`. Template yang ditulis dari
asumsi akan kehilangan `sandi` (dan `interval_detik`/`ether_pilihan`/`judul`), sehingga penerima mengisi berkas yang
tidak mempan: panel start, tetapi tidak pernah bisa login ke router dan tidak ada pesan yang menjelaskan sebabnya.
Cetak kuncinya dulu (`python3 -c "import json;print(list(json.load(open('data/setelan.json'))))"`), lalu susun
template lengkap dengan placeholder.

**Smoke-test menulis berkas runtime KE DALAM `data/` — bersihkan SESUDAH uji, bukan sebelumnya.** Sekali
`python3 server.py` dijalankan untuk membuktikan panel start, folder `data/` mendapat `admin.json`,
`akses_admin.txt` (berisi **sandi panel yang sebenarnya**), `kumpul.log`, dan `ping-log-*.csv`. Kalau arsip dirakit
sesudah uji tanpa pembersihan ulang, sandi panel ikut terkirim. Urutannya: uji → hapus semua `data/*` kecuali
`CONTOH-*` → rakit arsip → **buka arsipnya dan periksa** (`unzip -l`, lalu baca isi `data/`), jangan percaya pola
exclude. Jalankan uji di salinan folder kalau ingin menghindari masalah ini sama sekali.

**Katakan batas hosting di depan.** Panel ini butuh proses Python (stdlib, tanpa pip). Di shared hosting PHP ia
hanya menyajikan `web/*.html` tanpa data sama sekali — sampaikan sebelum operator mengunggah, karena gejalanya
(panel tampil, semua angka nol) mudah disalahartikan sebagai panel rusak. Di VPS, jalankan dengan
`MIKROTIK_PORT=<port> python3 server.py` dan batasi API router ke IP hosting itu (`/ip service set api
address=<ip>/32`).

### Panel STATIS untuk hosting PHP (tampil sama, data = potret terakhir)

Bila operator tetap mengunggah ke hosting PHP, jangan kirim `server.py` — kirim **HTML yang sama + dua berkas JSON**
sebagai pengganti API. Panel aslinya hanya memanggil tiga rute (`api/sesi`, `api/data`, `api/ping`), jadi cukup
menyisipkan satu blok `<script>` sebelum `</head>` yang membelokkan ketiganya:

```js
(function(){
  const balas=(o)=>new Response(JSON.stringify(o),{headers:{'Content-Type':'application/json'}});
  const asli=window.fetch.bind(window);
  window.fetch=function(u,o){
    const s=String(u||'');
    if(s.indexOf('api/sesi')>=0) return Promise.resolve(balas({masuk:true,setelan:false}));
    if(/api\/(keluar|masuk|sandi|setelan|uji)/.test(s))
      return Promise.resolve(balas({ok:false,error:'panel statis: aksi tulis dimatikan'}));
    return asli(u,o);
  };
})();
```

Struktur unggahan (isi zip = isi folder `mikrotik/`, bukan folder pembungkus):
`index.html`, `ffth.html`, ikon, `api/data`, `api/ping`, dan `api/.htaccess` berisi
`<FilesMatch "^(data|ping)$">ForceType application/json</FilesMatch>` — tanpa itu berkas tanpa ekstensi disajikan
`application/octet-stream` dan sebagian hosting menolaknya.

Aturan yang membuat ini benar, bukan setengah jadi:
- **Ambil potret dari panel hidup**, jangan mengarang: `curl -s :8101/api/data -o api/data` dan sama untuk `api/ping`.
- **Sediakan `segarkan.sh`** di paket (`curl` dua rute itu → zip ulang) supaya operator bisa memperbarui data sendiri;
  sebut di chat bahwa data di hosting TIDAK real-time — itu batas nyata, bukan bug.
- **Verifikasi dengan klik nyata**, bukan hanya `curl` 200: buka di browser headless dan baca judul + angka (ping,
trafik, jumlah PPPoE aktif) + `pageerror` harus 0. Panel yang "terbuka" tetapi semua angka nol = `api/data` gagal
dimuat (biasanya `.htaccess` tidak terbaca atau path folder salah).
- **Halaman "Mohon tunggu sebentar…" / "One moment, please…" (≈12 KB, reload 5 dtk) bukan panel kita** — itu
tantangan bot hosting. Jangan men-debug CSS saat yang muncul justru halaman itu; periksa `<title>` respons dulu.

**Jebakan uji lokal: port yang sudah dipakai proses lain memberi "bukti" palsu.** Dua kali dalam satu sesi,
`python3 -m http.server <port>` gagal bind (port dipakai proses Node proyek lain) sehingga browser headless
membuka **proyek yang sama sekali berbeda** dan laporan "judul: …" tampak seperti panel rusak. Sebelum menguji:
pilih port yang benar-benar bebas (`ss -lnt | grep :<port>`), lalu **cocokkan `<title>` yang diharapkan**
(`ANAZMEDIA MONITORING SYSTEM`) — kalau judul lain, server uji tidak pernah hidup, bukan panelnya salah.

### LIVE (iframe ke panel VPS) vs STATIS vs PUSH FTP — pilih dari yang operator minta

Kalau operator bilang **"sama persis seperti di VPS"** atau **"tidak mau upload ulang"**, jangan kirim HTML+JSON:
kirim satu `index.html` yang membingkai panel VPS (`<iframe src="http://<ip-vps>:<port>/mikrotik/">`) plus pesan
cadangan yang muncul bila bingkai diblokir. Login, setelan, ping real-time, dan semua tombol berfungsi karena yang
ditampilkan memang panel VPS — dan datanya tidak pernah perlu disegarkan. Verifikasinya: browser headless harus
melihat **dua frame** dan frame kedua berjudul panel + satu angka hidup (ping ms) terbaca.

**Yang memblokir bingkai hampir selalu MIXED CONTENT, bukan `X-Frame-Options`.** Domain yang sudah HTTPS tidak
bisa membingkai panel `http://<ip>:<port>`: Chrome membuang frame (URL frame kosong, pesan cadangan muncul) dan
melepas header tidak menolong. Pilihan: TLS di depan panel VPS, atau jangan pakai iframe. Kalau operator ingin data
statis yang menyegarkan diri, tambahkan push tiap menit (FTP: wizard `getpass` → `~/.mikrotik-ftp.env` 0600 → uji
login sebelum simpan; atau lewat **MCP hosting** yang lebih rapi — lihat `references/hosting-mandiri-php-routeros.md`).

**Jalur kredensial FTP: minta USERNAME, jangan menebaknya.** Operator hampir selalu hanya mengirim sandi
(sering sandi cPanel-nya), dan sandi tanpa nama akun tidak bisa dipakai. Yang diminta cuma satu baris:
cPanel → pojok kanan atas `Logged in as: <user>`, atau FTP Accounts → kolom `Login` (`<user>@domain`).
Batas percobaan: **maksimal 3–4 kandidat nama, lalu berhenti.** Pure-FTPd menghitung setiap kegagalan, dan
bila IP kena fail2ban jalur FTP ikut tertutup — padahal FTP justru satu-satunya yang masih terbuka saat WAF
menolak HTTP/MCP. Setelah itu: minta username, atau tawarkan mode LIVE yang tidak butuh akses berkas sama sekali.
Uji ulang setiap kali operator bilang "sudah coba": sebut **IP publik yang diharapkan**
(`curl -s https://api.ipify.org`) di samping hasilnya, supaya jelas apakah yang berubah di sisi hosting atau
IP VPS-nya memang lain. Baca header dengan `curl -D` (GET), bukan `-I`: server panel ini membalas
`501 Unsupported method ('HEAD')` sehingga pemeriksaan header berbasis HEAD selalu tampak gagal.

Dinding hosting yang harus dikenali lebih dulu: halaman **"Mohon tunggu sebentar…"** = tantangan bot hosting (bukan
panel kita), dan **Imunify360** menolak IP VPS dengan JSON `Accesses denied … IPs used for automation should be
whitelisted` (403; UA/HTTP1.1/Camoufox semuanya tetap 403) — yang benar minta whitelist IP, dan blokir itu juga
memutus MCP server hosting. Bila `curl` gagal `sslv3 alert handshake failure`, coba `--http1.1` atau
`--ciphers 'DEFAULT@SECLEVEL=1'` sebelum menyimpulkan host mati.

**Sebelum menyalahkan kode PHP-nya: uji port keluar hosting ke `portquiz.net:<port>`** (host yang menerima semua
port). Dari PHP/cron hosting, 80/443/587/993/22/53 biasanya lolos sedangkan 8080/8728/16351/16443 ditolak RST —
itu bukti hosting memblokir outbound non-standar, jadi panel tidak akan pernah bisa memanggil RouterOS API
langsung, berapa pun port yang dipakai di router. Sertakan hasil uji ini di laporan supaya yang diminta ke support
jelas (`<ip-router>:<port> TCP`), bukan menambal kode berkali-kali.

Arah sebaliknya juga sering tertutup dan wajib diuji sebelum menjanjikan kemandirian: router → hosting gagal
TLS (`handshake failed`; RouterOS 6.49 tidak memenuhi syarat TLS server hosting) dan HTTP 80 tetap dibalas
halaman Imunify. Kemudian: **hosting yang mengizinkan iframe tetapi memblokir outbound hanya bisa mandiri lewat
relay** — katakan itu, jangan menjual "pindah port" sebagai solusi.

Resep lengkap tiga bentuk (isi zip, kode blok pembelok, wizard FTP, tabel keputusan):
`references/publikasi-panel-ke-hosting.md`.

