# Gerbang FP + perintah probe (hajar web)

## Baseline soft-404
```bash
R=$RANDOM
curl -s -o /tmp/base -w '%{http_code} %{size_download} %{content_type}\n' "$B/zz-$R-$R.txt"
# bandingkan tiap kandidat dengan baseline: status + ukuran + content-type
```
Kandidat hanya hidup bila status/ukuran/tipe **berbeda** dari baseline, dan isinya bukan `<title>` SPA.

## Berkas sensitif (jalankan hanya setelah baseline)
```bash
for p in /.env /.env.local /.git/config /.aws/credentials /backup.zip /config.json /docker-compose.yml; do
  printf '%-24s %s\n' "$p" "$(curl -s -o /tmp/x -w '%{http_code} %{size_download} %{content_type}' -m 12 -A "$UA" "$B$p")"
done
```
Enam saringan sebelum disebut temuan: (1) baseline berbeda, (2) bukan HTML/SPA, (3) stabil 3×, (4) isi konsisten dengan nama berkas (zip jangan `text/plain`), (5) host menjalankan aplikasi nyata (endpoint API hidup), (6) ada aksi lanjutan/kompromi yang terbukti.

## CORS
```bash
curl -s -o /dev/null -D /tmp/c -X OPTIONS "$API/path" \
  -H 'Origin: https://evil.example' -H 'Access-Control-Request-Method: GET'
grep -iE '^access-control' /tmp/c
# ulangi dengan Origin sendiri sebagai kontrol
```
Temuan hanya bila: ACAO merefleksi (termasuk `null`), **ACAC: true**, sesi berbasis cookie `SameSite=None`, respon berbeda antara dengan/tanpa sesi, dan ada bukti browser lintas-origin dengan `credentials:'include'`.

## Cache deception / poisoning
```bash
curl -s -o /dev/null -D /tmp/c "$API/data" -w '%{http_code}\n'
curl -s -o /dev/null -D /tmp/c2 "$API/data/styles.css" -w '%{http_code}\n'
grep -iE '^(cf-cache-status|x-cache|cache-control|age|vary|content-type)' /tmp/c /tmp/c2
```
`no-store`/`BYPASS` = tertutup. `HIT` dengan isi privat = temuan.

## Open redirect
```bash
for q in '?redirect=https://evil.example' '?redirectUrl=https://evil.example' '?returnUrl=//evil.example' '?next=//evil.example'; do
  curl -s -o /dev/null -D /tmp/r -w "$q %{http_code} %{redirect_url}\n" "$B/path$q"
done
```
Temuan hanya bila `Location` menuju domain lain (bukan redirect internal router).

## Pemetaan API dari bundle
```bash
curl -s "$B/" | grep -oE '<script[^>]+src="[^"]+"' | sed 's/.*src="//;s/"$//'
curl -s "$B/assets/index-*.js" -o /tmp/b.js
grep -oE 'https://[a-z0-9.-]+\.<domain>[a-zA-Z0-9/_.-]*' /tmp/b.js | sort -u
grep -oE '/api/v[0-9]/[a-zA-Z0-9/_{}$.-]+' /tmp/b.js | sort -u
```

## Metadata program (wajib sebelum putaran 1)
```bash
curl -s "https://hackenproof.com/programs-api/programs/<slug>" | python3 -c "
import json,sys; d=json.load(sys.stdin)
for k in ('min_reputation_points','submission_cost','max_bounty','kyc_required','poc_required','start_date'):
    print(k, d.get(k))
print((d.get('focus_area') or '')[:3000])"
```

## Gerbang kandidat hasil mesin (audit sumber / kode)
Mesin paralel selalu mengembalikan lebih banyak kandidat daripada temuan. Sebelum satu pun ditulis sebagai temuan, jalankan
urutan berikut pada kandidat dengan dampak tertinggi.

1. **Telusuri prasyarat di jalur yang sama** — buka fungsi yang memanggil jalur kandidat, bukan hanya header fungsinya:
```bash
# cari penjaga otorisasi di jalur yang sama & sekitarnya
grep -nE 'ensurePermission|requireAuthorizedAccount|hasUnlockSession|ensureApproved|authorizeAll' <berkas>
sed -n '<awal>,<akhir>p' <berkas>   # baca blok lengkap termasuk pemanggil
```
Kalau prasyarat izin tetap dipanggil di bawah header (mis. `await this.ensurePermission(origin)`), kandidat "tanpa izin" gugur.

2. **Bandingkan jalur tetangga yang memunculkan prompt** — perbedaan itulah buktinya, bukan dugaan:
```bash
grep -nE 'requestExternalApproval|confirmSigning|requestUserApproval' <berkas-handler>
```
Satu jalur memanggil, jalur lain tidak → kandidat hidup dengan dampak sesuai yang benar-benar bisa dicapai jalur itu.
Semua jalur serupa tidak memanggil → desain, tulis gugur.

3. **Buka implementasi turunan sebelum menetapkan severity** — mode/parameter yang "tidak ditampilkan" perlu dicek ke kuncinya:
```bash
grep -rn '<namaParameter>|<NAMA_KONSTANTA>' --include=*.ts <src> | head
```
Kalau kunci yang dipakai tetap milik akun yang di-approve (hanya sub-alamat/index berbeda), plafon Low — tulis begitu.

4. **Buktikan kepemilikan host sebelum klaim "pihak ketiga"** — nama domain yang berbeda dari brand bukan bukti:
```bash
python3 - <<'PY'
import dns.resolver as R
for t in ('CNAME','A','NS'):
    try: print(t, [str(x) for x in R.resolve('<host>', t)])
    except Exception: print(t, '-')
PY
curl -s -m 20 "https://rdap.org/domain/<apex>" -H 'User-Agent: Mozilla/5.0' | head -c 400
```
`CNAME → <nama>.pages.dev` / NS milik vendor = host itu milik vendor (first-party) → kandidat auto-connect/hardcoded origin gugur.

5. **Tulis plafon jujur di ledger**: `hidup (plafon Low–Medium) · alasan` atau `gugur · alasan teknis` — plus daftar kelas yang
   belum diuji. Verdict yang menyebut "0 temuan High/Critical" dengan alasan per kandidat lebih berguna daripada daftar kandidat mentah.

