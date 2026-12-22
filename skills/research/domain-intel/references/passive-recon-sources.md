# Sumber recon pasif tambahan (di luar skrip bawaan)

Skrip `scripts/domain_intel.py` memakai crt.sh + WHOIS + DoH. Untuk pekerjaan
pemetaan yang lebih lengkap (subdomain banyak, arah IP→domain, sertifikat),
tiga sumber berikut menutup celahnya. Semua contoh sudah diuji dan tidak butuh
API key.

## 1. crt.name — subdomain cepat, teks polos

```
GET https://crt.name/v1/search?apex=<domain>
```

- Balasan **teks polos**, satu host per baris — tidak perlu parse JSON.
- Jauh lebih cepat daripada crt.sh: 600 subdomain `example.com` ≈ 0,6 detik.
- **Hanya menerima apex.** `apex=1.2.3.4` dibalas
  `invalid apex: publicsuffix: cannot derive eTLD+1`. Host dalam
  (`dpc.mcy.mybluehost.me`) juga bukan apex — hitung dulu apex-nya.
- `apex` tidak boleh IP; untuk masukan IP lakukan reverse-IP dulu (bagian 2).

Apex sederhana: dua label terakhir, dengan pengecualian `co.id, go.id, ac.id,
or.id, web.id, my.id, co.uk, com.au, co.jp, com.br, co.in, com.sg` → tiga label.

Cadangan bila crt.name kosong/berubah: `https://crt.sh/?q=%25.<domain>&output=json`
(baca `name_value`, pisah per newline, buang awalan `*.`).

## 2. Reverse IP — domain yang menunjuk ke satu IP

Empat sumber, gabungkan lalu dedupe. Tidak ada satu pun yang lengkap.

| Sumber | Bentuk | Catatan |
|---|---|---|
| PTR `socket.gethostbyaddr(ip)` | hostname | sering satu-satunya jejak untuk IP kecil |
| `https://api.hackertarget.com/reverseiplookup/?q=<ip>` | teks, satu per baris | balasan `No DNS A records found` = kosong, bukan error |
| `https://otx.alienvault.com/api/v1/indicators/IPv4/<ip>/passive_dns` | JSON `passive_dns[].hostname` | riwayat, bukan hanya yang aktif |
| `https://rapiddns.io/sameip/<ip>?full=1` | HTML tabel | **parse per baris `<tr>`** |

**Jebakan RapidDNS:** mengambil semua domain dari HTML ikut memasukkan
`cdn.jsdelivr.net`, `fonts.googleapis.com`, `google.com`, `hackerone.com` —
domain aset halaman, bukan penghuni IP. Ambil hanya `<tr>` yang memuat IP target,
lalu kolom `<td>` pertama. Bukti: IP Cloudflare → 35 domain asli dengan parse
per baris, ratusan sampah tanpa filter.

**Jangan reverse-IP untuk IP privat/loopback** (127/8, 10/8, 172.16/12,
192.168/16, 169.254/16): hasilnya sampah (pernah muncul “101 domain” untuk
`127.0.0.1`). Deteksi dengan `ipaddress.ip_address(t).is_private/is_loopback/
is_link_local`.

## 3. Sertifikat TLS saat verifikasi dimatikan

`ssl.getpeercert()` mengembalikan **dict kosong** bila `verify_mode=CERT_NONE` —
penerbit, SAN, dan masa berlaku hilang, padahal handshake sukses.

```python
der = ss.getpeercert(binary_form=True)
pem = ssl.DER_cert_to_PEM_cert(der)
# tulis ke berkas sementara, lalu:
cert = ssl._ssl._test_decode_cert(jalur)   # dict sama seperti getpeercert()
```

Protokol usang (TLS 1.0/1.1) diuji terpisah: `SSLContext` dengan
`minimum_version == maximum_version == TLSv1` lalu coba handshake; berhasil =
protokol masih aktif.

## 4. Urutan pemetaan yang terbukti

Untuk masukan **domain**: apex → crt.name (subdomain) → resolve A tiap host →
kelompokkan per IP → reverse-IP tiap IP untuk domain tetangga (pivot).

Untuk masukan **IP**: reverse-IP → apex tiap domain → crt.name per apex →
resolve semua → simpan hanya host yang A-nya benar-benar IP itu (“satu server”).
Batasi jumlah apex yang dienumerasi (mis. 10) dan jumlah host yang di-resolve
(mis. 700); tanpa batas, satu IP Cloudflare/shared hosting menarik ribuan host.

Pisahkan tegas antara **memetakan** (pasif, aman) dan **memindai** (aktif).
Host hasil pemetaan dari IP bersama bisa milik penyewa lain — pindai hanya bila
operator menyatakan berhak (checkbox terpisah, bawaan mati). Subdomain dari apex
yang dimasukkan sendiri boleh ikut dipindai (checkbox bawaan hidup).

## 5. CNAME lewat DoH JSON + triase kandidat takeover

Saat interpreter yang berjalan tidak punya `dnspython` dan VPS tidak punya `dig`/`host`, DNS tetap bisa
ditanyakan lewat DoH JSON Cloudflare — HTTP biasa, tanpa dependensi:

```
GET https://cloudflare-dns.com/dns-query?name=<host>&type=CNAME   header: Accept: application/dns-json
```

`Answer[].type` 5 = CNAME, 1 = A; `Status` 0 = NOERROR, 3 = NXDOMAIN. Alat siap pakai:
`scripts/doh_cname.py <berkas-atau-host> [--fingerprint] [--json keluar.json]` — mencetak A, CNAME,
kelas target, dan penanda `HIDUP` / `tanpa-A` / `DANGLING-KANDIDAT`.

**Kontrol wajib sebelum menafsirkan hasil:** resolve `example.com` dulu. Kalau DoH tidak menjawab
(`Status` -1 di semua baris), itu jaringan yang mati — bukan "semua host kosong".

Kelas target CNAME menentukan langkah berikutnya, bukan sekadar catatan:

| Target CNAME | Artinya | Tindakan |
|---|---|---|
| `k8s-*.<region>.elb.amazonaws.com` | satu ingress k8s melayani banyak host | petakan **per layanan**, jangan per host; sapu path di semua host satu LB |
| `*.cloudfront.net` | cermin statis/CDN | jarang punya logika server — turunkan prioritas |
| `*.execute-api.<region>.amazonaws.com` | API Gateway | semua path 403 `Missing Authentication Token` = rute tertutup; bukan temuan |
| `*.pages.dev`, `*.vercel-dns*` | hosting pihak ketiga milik vendor | bukti kepemilikan infra pihak ketiga, bukan "di luar kendali vendor" |

**Triase takeover:** CNAME ke resource yang MASIH HIDUP bukan kandidat. Kandidat hanya bila targetnya
NXDOMAIN / tidak menjawab sementara nama depannya masih resolve, dan sesudah itu wajib difingerprint
(`NoSuchBucket` untuk S3, teks 404 GitHub Pages, `No such app` Heroku, `404 Web Site not found` Azure,
`Missing Authentication Token` API Gateway). Tanpa penanda, tulis sebagai kandidat — jangan sebagai temuan.

**Status 200 pada jalur acak ≠ takeover.** SPA dan GitHub Pages menyajikan halaman yang sama untuk jalur apa
pun, jadi "/jalur-karangan-123 tetap 200" hanya berarti aplikasi masih hidup; sebaliknya 404 berpenanda
`There isn't a GitHub Pages site here` barulah kandidat. Baca penanda teks, jangan status kode.

**Domain yang muncul di SAN sertifikat target belum tentu pihak lain.** Sebelum menyelidikinya sebagai
aset tetangga, bandingkan target CNAME/CDN-nya (mis. distribution CloudFront) dengan domain utama — nama
yang menunjuk distribution yang SAMA adalah milik pemilik yang sama, bukan dangling dan bukan "di luar
kendali vendor".
