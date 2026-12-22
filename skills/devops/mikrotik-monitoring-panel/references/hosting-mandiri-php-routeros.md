# Panel MikroTik mandiri di hosting (tanpa VPS)

Tujuan: `https://<domain>/mikrotik/` menampilkan data PPPoE/hotspot/ping LIVE dari router,
tetap hidup walau VPS mati. Tiga jalur, berurut dari paling murah ke paling mandiri.

| jalur | butuh | data | VPS mati |
|---|---|---|---|
| statis + penyegar di VPS | akses berkas (MCP/FTP) | potret, jeda = interval segar | halaman hidup, angka beku |
| iframe ke panel VPS | panel VPS punya **HTTPS** | live | halaman menampilkan pesan |
| **PHP di hosting + RouterOS API** | hosting bisa PHP + router terjangkau + sandi di hosting | **live, mandiri** | **tetap jalan** |

## Jalur MCP hosting (DomaiNesia "AI Agent Access")

Lebih rapi daripada FTP dan tidak terkena fail2ban. Konfigurasi yang dikirim panel hosting:
URL `https://mcp.<domain>/`, transport Streamable HTTP, header `Authorization: Bearer <key>`.

Jebakan yang sudah terbukti, semuanya harus ditangani sebelum menyalahkan kredensial:

- **TLS**: `curl` default bisa gagal `sslv3 alert handshake failure`; `--http1.1` (atau
  `--ciphers 'DEFAULT@SECLEVEL=1'`) langsung 200. Selalu coba itu dulu.
- **Imunify360**: dari IP datacenter balasannya `403 {"message": "Access denied by Imunify360
  bot-protection. IPs used for automation should be whitelisted"}` — UA browser, HTTP/1.1, dan
  browser Camoufox semuanya tetap 403. Yang benar: minta operator whitelist **IP publik VPS**
  (`curl -s https://api.ipify.org`) di Imunify360 / tiket support. Tanpa itu MCP mati total.
- **Sesi**: `initialize` membalas header `Mcp-Session-Id`; setiap permintaan berikutnya wajib
  mengirimkannya. `notifications/initialized` dibalas **202 tanpa body** — parser yang `json.loads`
  mentah akan crash; perlakukan body kosong sebagai `{}`.
- **Home cPanel tidak bisa ditebak**: `list_files {"path":"~"}` gagal dengan pesan yang justru
  memberi jawabannya (`The directory "/home/<user>/~" does not exist`). Ambil `/home/<user>` dari
  situ, lalu `public_html`.
- Tool yang dipakai: `list_files`, `create_file` (teks), `upload_file` (`content_base64` untuk
  biner), `edit_file`, `create_directory`, `chmod_file`, `compress_files`. Pola klien minimal:

```python
def _post(payload, sid=None):
    h = {'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json',
         'Accept': 'application/json, text/event-stream', 'User-Agent': 'hermes-mcp/1.0'}
    if sid: h['Mcp-Session-Id'] = sid
    ...
    raw = r.read().decode('utf-8', 'replace')
    if 'data:' in raw[:200]:                    # balasan SSE
        raw = next(l[5:].strip() for l in raw.splitlines() if l.startswith('data:'))
    if not raw.strip(): return {}, (r.headers.get('Mcp-Session-Id') or sid)
    return json.loads(raw), (r.headers.get('Mcp-Session-Id') or sid)
```

- **Cache hosting**: setelah menimpa `index.html`, permintaan tanpa query bisa masih menyajikan versi
  lama (`X-Cache-Status`, `s-maxage=10`). Verifikasi dengan `?v=$(date +%s)` sebelum menyimpulkan
  unggahan gagal.

## Iframe: yang memblokir biasanya MIXED CONTENT, bukan X-Frame-Options

Domain yang sudah punya HTTPS tidak bisa membingkai panel `http://<ip>:<port>` — Chrome memblokir
mixed content, frame kedua lahir dengan URL kosong dan pesan cadangan yang muncul. `Header always
unset X-Frame-Options` **tidak menolong** kasus ini. Pilihan: pasang TLS di depan panel VPS
(reverse proxy), atau jangan pakai iframe (statis/PHP). Gejala di browser headless: `len(frames)==2`
tetapi `frames[1].url == ''` dan `frames[1].title()` kosong.

## PHP di hosting: klien RouterOS API (terbukti)

Protokolnya sama dengan klien Python, dan `*.php` berjalan di cPanel mana pun.

- Encode panjang: `<0x80` satu byte; `<0x4000` dua byte `0x80|len>>8`, `len&0xFF`; lalu `0xC0`/`0xE0`/`0xF0`
  untuk 3/4/5 byte. Kalimat ditutup byte `0x00`.
- Login modern (ROS 6.43+) menerima `/login` + `=name=` + `=password=` dan membalas **hanya** `!done`
  (7 byte: `05 !done 00`). Jangan tafsirkan balasan kosong sebagai gagal.
- **Bug PHP yang menipu**: `if (!$r)` menganggap array kosong sebagai gagal, padahal `!done` memang
  menghasilkan array kosong. Cek `$this->error !== ''`, bukan hasil array-nya.
- Selalu kirim `=.proplist=name,rx-byte,tx-byte,type` (atau field yang dipakai saja). Tanpa proplist,
  `/interface/print` + 395 hotspot aktif bisa memakan **~7 detik** per permintaan; dengan proplist turun
  ke ratusan milidetik.
- Cache di luar web root (`/home/<user>/mikrotik-cache/data.json`, umur 10 detik) supaya halaman tetap
  cepat dengan 300+ sesi dan router tidak dihantam tiap refresh.
- Rahasia di luar `public_html` (`/home/<user>/mikrotik-akses.php`, mode 0600) + `.htaccess` di `api/`
  yang menolak `*.json`/`*.bak`.
- Endpoint mengikuti nama yang sudah dipanggil `index.html` (`api/data`, `api/ping`, `api/sesi`, …)
  lewat `.htaccess` rewrite, supaya panel tidak perlu diubah.

### Membuktikan kemandirian (tanpa mematikan VPS)

1. Hentikan pengunggah potret (`pm2 stop segar-mcp`).
2. Panggil `https://<domain>/mikrotik/api/data` dua kali selang 30 detik.
3. Lulus bila `diperbarui` **bertambah** dan jumlah PPPoE aktif sama dengan panel VPS — artinya angka
   datang dari router, bukan berkas beku. Kalau gagal, hidupkan lagi pengunggahnya (tidak ada jendela mati).

### Harga keamanan yang harus disebut di depan

Kemandirian memaksa **sandi API router tersimpan di hosting**, dan router harus terjangkau dari internet.
Tawarkan dua peredam sebelum mengerjakan: buat user API read-only khusus panel host (`/user add
name=panelhost group=read address=<ip-hosting>/32`) dan batasi `/ip service set api address=<ip>/32`.
Jangan pernah membuka 8728 ke semua alamat hanya agar hosting bisa bertanya.
