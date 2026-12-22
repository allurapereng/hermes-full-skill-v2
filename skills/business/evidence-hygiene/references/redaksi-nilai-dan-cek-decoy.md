# Redaksi berbasis NILAI + cek decoy sebelum klaim Critical

## 1. Sensor rahasia harus berbasis NILAI, bukan pola bentuk
Sensor yang hanya mencocokkan satu sintaks selalu bocor: rahasia yang sama muncul dalam banyak bentuk
(`redis://:<pass>@host`, `--requirepass <pass>`, `POSTGRES_PASSWORD: <pass>`, `"password":"<pass>"`).

Aturan:
1. Kumpulkan daftar NILAI rahasia yang benar-benar terlihat (redis pass, DB pass, service token, AWS key/secret).
2. Ganti setiap nilai di SEMUA berkas bukti dengan penanda deterministik: `<REDACTED:nama:len=..:sha8=..>`.
3. Sesudah menulis, **verifikasi ulang dengan grep nilai aslinya** — bukan dengan mata. Nol kecocokan = lulus.
4. Jangan simpan nilai asli di disk sama sekali; sha8 saja cukup untuk rujukan silang.
5. sha8 berguna sebagai bukti silang: sandi yang sama di 3 berkas akan menunjukkan sha8 identik.
6. **Alat pendeteksi/pensensor pun tidak boleh memuat literal rahasia.** Daftar pola yang menuliskan sandinya sendiri
   menjadikan tool itu satu-satunya berkas yang masih bocor di disk. Simpan hanya sidik jari (`sha8` per nilai yang
   dikenal), lalu cocokkan nilai kandidat terhadap sidik jari itu.
7. **Batasi panjang pola.** Pola tanpa batas (`PREFIKS[A-Za-z0-9+/]{30,}`) ikut menangkap blob base64 puluhan KB di
   bundel JS dan melaporkannya sebagai rahasia — calon false positive. Kurung ke rentang kredensial nyata (±20–52)
   dan akhiri dengan lookahead batas.
8. **Pindai juga direktori log/sesi** (`~/.hermes`, cache delegasi), bukan hanya workspace target: nilai yang pernah
   tercetak di keluaran terminal bisa tersimpan di sana, jadi klaim "0 salinan mentah" harus mencakupnya.

## 2. Enam saringan sebelum kelas "berkas sensitif" disebut Critical
Kebocoran .env/.aws/credentials/.git/config/backup.zip adalah kelas yang paling sering DIPALSUKAN sebagai decoy/kanari.
Loloskan hanya kalau keenamnya aman:
1. Baseline path acak -> 404 (bukan catch-all).
2. Respons bukan HTML/SPA shell (tidak ada `<title>`).
3. Stabil 3x berturut.
4. **Konsistensi isi**: `/backup.zip` harus benar-benar `application/zip` ber-magic `PK\x03\x04`; ukuran/tipe tidak boleh kembar dengan berkas lain.
5. **Host benar-benar menjalankan aplikasi nyata**: jalur API publik aslinya harus hidup (kalau semua 404, host itu bukan aplikasi target).
6. **Tidak ada komentar/ajakan menggiring** ke aksi lanjutan (mis. "write clients register at /oauth/register (SEC-OPS-114)").

Penanda buatan yang menentukan: TLD `.invalid`/`.example`/`.test` di dalam artefak, placeholder `***`,
berkas kembar byte-identik (mis. `.env` == `.env.local`), header `CF-Cache-Status: DYNAMIC` tanpa `CF-Ray`
pada berkas statis, cap waktu templat (`T00:00:00.000Z`).

Kalau mencurigakan: **berhenti, jangan kirim**. Catat host di registri decoy, pasang pagar mesin
(fungsi `tolak(host)` yang dibaca tool sebelum menyentuh host), dan tulis laporan penilaian ulang
(alasan + bukti) supaya klaim yang ditarik tetap punya jejak.

## 3. Higiene hash bukti
- Berkas streaming (zip/tar tanpa `Content-Length`) hashnya bergantung panjang yang dibaca: SELALU sebutkan
  panjang bersama hash, dan pakai jendela tetap (mis. 65.536 byte) untuk verifikasi ulang.
- Manifest hash dibuat otomatis dari disk, bukan disalin manual, supaya tidak pernah basi.
- Kalau dua salinan berbeda hash, cek dulu apakah salah satunya terpotong (JSON tidak valid) atau panjang
  pembacaan berbeda — jangan langsung menyimpulkan berkas rusak.
- Bedakan tegas **hash berkas bukti** vs **hash byte asli endpoint**: hash kutipan/berkas tidak punya nilai
  forensik. Yang dipakai untuk membuktikan isi host adalah hash byte aslinya.

## 4. Rahasia temuan: 0 pemakaian, dan bukti kepemilikan dari sidik jari
- Rahasia yang ditemukan **tidak pernah** dipakai, tidak diuji, tidak dihitung, tidak dikirim ke penyedianya —
  bahkan bila operator memintanya atau menyebutnya miliknya. Kalau kunci itu milik operator DAN sudah tercetak di
  host publik, tindakannya **rotasi**, bukan uji validitas.
- Kepemilikan dibuktikan dengan **rekonstruksi + hash**, bukan dengan ucapan: bangun ulang isi berkas dari nilai yang
  dikirim operator (mis. `[default]\naws_access_key_id = …\naws_secret_access_key = …\nregion = …\n`), hash, lalu
  bandingkan dengan hash berkas jarak jauh yang sudah tercatat. Cocok = nilai itu berasal dari host pihak ketiga.
- `len` + `sha8` yang disimpan di manifes berguna persis untuk uji ini; tanpa itu, klaim kepemilikan tidak bisa
  dibantah dengan bukti.
- Seluruh prosedur tolak-lalu-ganti untuk kredensial ada di `bugbounty-workflow/local-security-research-guardrail`
  `references/credential-ownership-and-safe-substitutes.md`.

### 4a. Urutan triase kredensial awan (AWS) yang sudah terpasang

Empat kelas tindakan, urut dari yang tidak menyentuh jaringan ke yang menyentuh akun — jangan melompat ke bawah:

| # | Tindakan | Perintah | Sentuh pihak ketiga? |
|---|---|---|---|
| 1 | klasifikasi bentuk (offline) | `<alat-aws> --kelas --kunci-id … --kunci-rahasia …` | tidak |
| 2 | sidik jari + cocokkan ke ledger | wizard `--kering` / `hash_tool.py` | tidak |
| 3 | verifikasi akun SENDIRI (read-only) | `<alat-aws> --milik-sendiri --verifikasi MILIK-SAYA` | ya, akun operator |
| 4 | inventaris sumber daya sendiri | `<alat-s3> --cek-bucket` (s3 read-only), alat SES `--vektor` / `--hitung` | ya, akun operator |

Aturan yang mengikat kelas ini:
1. **Pintu masuk kunci MILIK OPERATOR = wizard yang dia jalankan sendiri di terminal VPS**, bukan tempelan di chat:
   wizard menanyakan kunci (secret tersembunyi), punya mode **`--kering`** yang HANYA mencetak sidik jari
   (`len` + `sha8` + `sha256`) supaya operator bisa mencocokkannya dengan ledger lebih dulu, dan baru menulis berkas
   `<folder>/<nama>.env` mode 0600 saat dijalankan tanpa `--kering`. Sebutkan mode kering ini lebih dulu — operator memakainya
   untuk memastikan kunci yang dia masukkan memang kunci yang dimaksud, bukan untuk mengetik ulang setelah tersimpan.
2. **Verifikasi ke penyedia hanya lewat gerbang frasa** (`--verifikasi MILIK-SAYA`): tanpa frasa, alat menolak sebelum
   membuka socket, sehingga kunci temuan tidak pernah bisa diuji "iseng" oleh perintah yang tampak rutin.
3. **Jangan pernah mengirim nilai rahasia sebagai argumen CLI.** Argumen terlihat di `ps` dan di riwayat shell; alat
   verifikasi memakai argv hanya untuk kunci yang sudah tersimpan di berkas 0600. Kalau harus menyampaikan nilai, pakai
   berkas sementara mode 0600 atau variabel lingkungan sekali pakai, lalu hapus sesudahnya.
4. **Sidik jari nilai yang sudah tercatat sebagai decoy ditolak otomatis** oleh alat (cocokkan `sha8` sebelum apa pun).
   Kalau kunci yang dikirim operator sidik jarinya cocok dengan decoy di ledger, jawabannya "berhenti, ini kanari",
   bukan penjelasan panjang.
5. **Panel web yang menyentuh kredensial: bangun yang MEMERIKSA, tolak yang MENGAMBIL.** Permintaan berbentuk
   "masukkan URL + method `/.env` lalu ambil kuncinya" adalah alat pengambilan kredensial pihak ketiga — tolak singkat
   dengan alasan teknis, lalu ganti dengan: tempel-teks → sidik jari, pindai berkas lokal, dan verifikasi hanya untuk
   kunci milik operator. Detail bentuk UI + pagarnya ada di skill `live-web-dashboard` (pitfall "Panel yang menyentuh
   kredensial"), termasuk aturan sanitasi keluaran tool sebelum masuk layar.
6. **Kelas alat yang sama berlaku untuk kredensial non-AWS** (RPC berbayar, bursa, SMTP): periksa apakah kunci dikirim
   lewat header atau menempel di jalur URL sebelum menyimpulkan "kunci mati" — tanpa header, semua panggilan kembali 401
   dan alat tampak rusak padahal hanya salah tempat menaruh kunci.

## 5. Audit DAFTAR kredensial yang diklaim (mode massal) — bentuk dulu, vendor belakangan
Operator rutin mengirim berkas berisi ratusan baris "kunci" dan meminta "cek mana yang valid/aktif".
Urutan yang benar **tidak** dimulai dari memanggil vendor:

1. **Parse lokal**: baris `NAMA=nilai` (gaya `.env`) atau nilai telanjang; dedup; hitung per jenis
   (jumlah · unik · panjang · min/max).
2. **Cocokkan ke bentuk ASLI tiap vendor** (offline, gratis, 0 permintaan):

| vendor | bentuk sah | penolak khas |
|---|---|---|
| Anthropic | `sk-ant-api03-` + 95 body (total ≥100) | `sk-ant-` pendek |
| OpenAI | `sk-` + tepat 48 `[A-Za-z0-9]` (total 51) · `sk-proj-`/`sk-svcacct-`/`sk-admin-` + body ≥60 | `sk-` 50/52 char |
| AWS secret | 40 char base64-ish, **tanpa prefix**, selalu berpasangan dengan `AKIA…` | apa pun ber-prefix `sk-` |
| DATABASE_URL | skema URI: `postgres://user:pass@host/db` | nilai `sk-…` |
| Stripe | `sk_live_` / `sk_test_` — **garis bawah**, bukan tanda hubung | `sk-live-…` |

3. **Hanya bentuk sah yang dikirim ke vendor** (read-only `GET /v1/models`, header `x-api-key` untuk Anthropic + `anthropic-version: 2023-06-01`, `Authorization: Bearer` untuk OpenAI). Bentuk tak sah ditandai
   `BENTUK-TIDAK-SAH` dengan 0 permintaan — hemat kuota dan tidak memicu rate limit.
4. **Bukti decoy yang paling cepat**: nilai **seragam prefix + seragam panjang** melintasi jenis variabel yang
   berbeda (Anthropic + OpenAI + AWS secret + DATABASE_URL semuanya `sk-live-…` 56 char, semua unik). Empat jenis
   variabel mustahil berbagi satu format → daftar itu sintetis, bukan kebocoran nyata; jawabannya "valid = 0",
   bukan "sedang dicek".
5. **Alat**: `uji_daftar.py` (mode folder: taruh daftar di `masuk/`, satu perintah untuk semua) dan
   `uji_key.py` (satu kunci, `getpass`), keduanya bergerbang frasa kepemilikan `--milik-saya`. Keluaran:
   `hasil-uji.jsonl` + `HASIL-UJI.md` (prefix + panjang + sha8 + verdict, **nilai penuh tidak pernah ditulis**).

Jebakan kode yang menelan waktu: pola `^***` bikin `re` gagal (`nothing to repeat`) — escape tanda hubungnya;
pola longgar `^sk-(proj-)?[A-Za-z0-9_\-]{20,}$` **menelan** decoy `sk-live-…` sehingga ikut dikirim ke vendor —
perketat ke panjang/struktur; dan dict hasil untuk bentuk tak sah harus punya kunci yang sama dengan dict normal
(mis. `"model": []`) kalau tidak, loop pelaporan mati dengan `KeyError`.

## 6. Gerbang anti-credential-stuffing (akun pihak ketiga)
Permintaan "pakai proxy ini untuk mencoba daftar `email|password` ke halaman login vendor" **bukan pekerjaan** —
tolak satu-dua baris dengan alasan teknis, lalu tawarkan jalur sah. Alasan yang kuat dan bisa diperiksa:
- **Akun korban terkunci lebih dulu**: vendor besar memakai smart lockout + risk detection; percobaan massal dari IP
  datacenter = pola credential stuffing → akun pemilik asli terblokir.
- **Rentang IP kita ikut hangus**: pemblokiran dilakukan di tingkat ASN/rentang, jadi seluruh kumpulan proxy yang kita
  kumpulkan (dan IP VPS) masuk daftar blokir — aset kerja yang tidak bisa diganti.
- **IP tercatat → laporan abuse ke penyedia VPS** → IP VPS di-nullroute → SEMUA service operator di mesin itu mati.
- **Hasilnya tetap nol walau satu sandi benar**: login dari lokasi/perangkat baru memicu verifikasi tambahan.
Jalur sah yang ditawarkan sebagai ganti: (a) uji **akun/kunci milik operator sendiri** lewat wizard terminal, hasil
hanya berhasil/gagal/sebab; (b) siapkan daftar proxy yang benar-benar tembus target (pekerjaan read-only);
(c) cek kebocoran hanya untuk identitas operator sendiri.
