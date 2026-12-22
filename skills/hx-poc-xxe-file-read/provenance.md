# provenance.md — asal-usul dan perubahan

Licensi skill: **MIT** (tulisan sendiri; tidak menyalin kode vendor). Semua uji dilakukan di lab lokal,
tidak ada aset pihak ketiga yang dihubungi saat bukti diambil.

## Sumber utama (osv.dev), diunduh 2026-12-19 UTC

| URL | SHA-256 | Dipakai untuk |
|---|---|---|
| https://api.osv.dev/v1/vulns/CVE-2026-45071 | `05f011387aff66fc0c49bb8b911d7a2a1e53bf41bc5509f909e8ee67efa726fe` | Kelas: XXE local file disclosure via `DOMDocument::loadXML` + `validateOnParse`; CWE-611, GHSA-x6g4-fwcc-jj8w. Menjadi dasar klaim "DTD validation menyalakan lagi entity resolution". |
| https://api.osv.dev/v1/vulns/GHSA-5jff-8h8q-r5qx | `247096579217cb1057aff95234d9bddb4a7a160969d5f6142e0cece53279f611` | Varian Symfony `XmlUtils::parse()` (CVE-2026-123824); memuat fakta kunci **`LIBXML_NONET` memblokir `http://` tetapi tidak `file://`** — dipakai di bagian Jebakan dan diverifikasi ulang di lab (verification.md §6). |

Catatan isi GHSA-5jff-8h8q-r5qx: "`LIBXML_NONET` blocks `http://` but not `file://`, so a `file://` entity
is read from disk before the doctype rejection can run." Klaim itu diuji sendiri, bukan dikutip mentah.

## Sumber pendamping (Exploit-DB), sesuai penugasan

| URL | SHA-256 | Isi |
|---|---|---|
| https://www.exploit-db.com/exploits/52703 | `762ffd3baad02d91429d0c252df825e84cd3ff0751859fce5c1e2bf036af61c5` | pizzafy-1.0 (PHP/MySQL, 2026): pola parser sok terbuka di aplikasi PHP — dipakai sebagai konteks "endpoint impor PHP". |
| https://www.exploit-db.com/exploits/52705 | `6e67f97c6a4f8128613e0e6159e975fa9ff4e1d002d38f2c85532207b688e4ed` | Ruflo MCP Bridge 3.16.2 (CVE-2026-59726): contoh jalur "parser menerima masukan tak tepercaya lalu jadi RCE", dipakai untuk bagian eskalasi. |

EDB 52703/52705 bukan advisory XXE murni; keduanya dipakai sebagai konteks kelas, bukan sitasi teknis XXE.
Sitasi teknis XXE tetap dari dua entri OSV di atas.

## Yang diubah dari sumber

- Ditulis ulang sebagai prosedur 7 langkah dengan perintah `curl` ber-flag lengkap; sumber OSV hanya berisi
  deskripsi CVE dan diff perbaikan.
- Ditambah lab PHP 8.2 sendiri (`references/lab-xxelab.md`) untuk membuktikan perilaku, termasuk dua
  endpoint pembanding `nonet.php` (NONET tetap membaca file) dan `noent.php` (tanpa NOENT gagal).
- Ditambah teknik `php://filter/convert.base64-encode` dan catatan salah bentuk (entitas di atribut, CDATA).
- Semua keluaran di `verification.md` adalah tempelan asli dari sesi lab, bukan rekonstruksi.

## Batasan yang diakui

- Uji hanya pada PHP 8.2 + libxml bawaan image; perilaku `resolve_entities` di runtime lain (Java, .NET,
  Python) diringkas di `references/payload-xxe.md` dan **belum** diuji lab.
- OOB/parameter-entity hanya diuji sampai status 200 di lab, bukan dengan listener eksternal.
