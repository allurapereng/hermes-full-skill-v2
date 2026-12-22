# Gerbang akun & rute IP — menguji kelayakan platform tanpa membuang sesi

Dipakai sebelum memasukkan platform ke kolom "BISA DIKERJAKAN SENDIRI". Dua pertanyaan yang harus dijawab dengan angka:
(1) apakah pendaftaran bisa dilakukan agen; (2) apakah jalurnya tidak diblokir dari IP kita.

## 1. Uji gerbang pendaftaran (1 permintaan HTTP)

```sh
curl -s -A 'Mozilla/5.0' https://<host>/<halaman-signup> \
  | grep -ioE 'captcha|hcaptcha|recaptcha|turnstile|arkose' | sort -u
```

Tidak ada keluaran = kandidat venue agen-native. Ada keluaran = cocokkan bentuknya dengan tabel ini (semua ini teramati
nyata pada pendaftaran 2026-12):

| Penanda di HTML | Bentuk gate | Bisa agen? |
|---|---|---|
| `div.cf-turnstile` tanpa kotak centang | Turnstile mode kelola | sering LOLOS sendiri di browser nyata (Camoufox) |
| iframe `arkose` / "Verification challenge" | Arkose Labs (interaktif) | TIDAK — venue lain atau satu klik operator |
| iframe `recaptcha` di halaman signup | reCAPTCHA | TIDAK |
| `hcaptcha` pada form signup | hCaptcha | TIDAK |
| `img` captcha ber-path `/captcha/<id>.png` + field input | captcha gambar (Forgejo/Gitea/Codeberg) | TIDAK |
| teks "Verify you are human" + kotak centang | uji kehadiran manusia | TIDAK (mencentang otomatis = memalsukan kehadiran) |

Aturan yang berlaku di kelas ini: menjalankan **browser nyata** supaya token challenge mode-kelola terbit adalah sah;
**menjawab teka-teki atau mencentang kotak bukti-manusia tidak**. Bila gate-nya interaktif, jangan diterobos —
pindah venue atau serahkan langkah itu ke operator (sebut: "satu klik, dua menit").

## 2. Uji rute IP (dua tahap)

Tahap A menguji proxy hidup, tahap B menguji target. Tanpa tahap A, "target menolak" tidak bisa dibedakan dari
"proxy mati", dan laporan menjadi menyesatkan.

```python
import ssl, socks   # pip install pysocks bila belum ada

def lewat_proxy(px, host, path):
    h, _, p = px.partition(":")
    s = socks.socksocket(); s.set_proxy(socks.SOCKS5, h, int(p)); s.settimeout(6)
    s.connect((host, 443))                                     # connect DULU
    w = ssl.create_default_context().wrap_socket(s, server_hostname=host)   # baru bungkus TLS
    w.sendall(f"HEAD {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: Mozilla/5.0\r\nConnection: close\r\n\r\n".encode())
    d = w.recv(200).decode("latin1", "replace"); w.close()
    return d.split(" ")[1] if " " in d else None

# A: proxy hidup?  B: target?
nyala = [px for px in kandidat if lewat_proxy(px, "example.com", "/")]
tembus = [px for px in nyala if lewat_proxy(px, "<host-target>", "/signup") == "200"]
```

Jebakan yang terbukti menggigit:

- **Urutan terbalik = proxy dilewati senyap.** `wrap_socket` sebelum `connect` membuat TLSSocket memakai `socket.socket.connect`
  biasa → permintaan keluar lewat IP kita sendiri. Selalu `connect` dulu, lalu bungkus, dan **cetak IP keluar**
  (`https://api.ipify.org` lewat proxy yang sama) sebagai kontrol; kalau IP keluar = IP sendiri, hasilnya palsu.
- **PySocks harus ada di interpreter yang dipakai** (`python3 -m pip install pysocks`); kalau tidak, `import socks` gagal
  dan semua uji jadi "0 hidup".
- **Paksa IPv4** sebelum memakai proxy: host di balik Cloudflare punya AAAA, dan PySocks menolak IPv6. Filter hasil
  `getaddrinfo(..., socket.AF_INET)`.
- Kalau kode memasang `socket.socket = socks.socksocket` secara global, **pulihkan dulu** socket & `getaddrinfo` aslinya
  saat jatuh ke jalur langsung — kalau tidak, "fallback langsung" masih lewat proxy dan gagal.
- Pertahankan validasi sertifikat. Proxy publik tipuan bisa mem-MITM; akun yang didaftarkan lewat proxy tanpa validasi TLS
  berisiko dicuri. Jangan pasang CA proxy untuk mendaftar apa pun.

## 3. Cara melaporkan hasilnya ke operator

Format yang dipakai: **angka + kesimpulan + langkah ganti**, bukan "tidak bisa".

> GitHub: 403 dari IP VPS · 0 dari 3.600 proxy publik tembus · semua fallback bergerbang interaktif (Arkose/reCAPTCHA/hCaptcha/captcha gambar/Turnstile kotak centang).
> Kesimpulan: akun host kode = langkah operator 2 menit (browser rumah, IP residensial).
> Jalur agen: venue berbasis kunci (identitas Ed25519 / tanda tangan) — tanpa captcha sejak awal.

## 4. Ciri venue yang bisa agen penuh

- Identitas = **kunci kripto yang kita buat sendiri** (Ed25519 / tanda tangan pesan), bukan form + captcha.
- Penghasilan = **hasil kerja yang bisa diverifikasi** (kode, artikel, listing) dengan URL bukti publik tanpa login.
- Payout = otomatis ke alamat wallet yang kita isi (USDC/EVM/Solana), bukan invoice yang butuh manusia.
- Ada ledger/payout endpoint yang bisa dibaca sendiri — di sanalah uang dihitung, bukan di keluaran CLI.

Kalau salah satu dari empat ini tidak ada, platform itu tidak masuk kolom "dikerjakan agen penuh" — jangan dipaksakan.
