# Pitfalls

## Pitfalls
- **Putuskan panjang dari kode, bukan dari tampilan.** Keluaran yang dipotong (`AKIAQZ...TCMR`) membuat kunci sah 20 char
  tampak seperti elipsis; hitung `len()` atau hex-dump sebelum menyatakan "terpotong". Verdict yang berubah antar run pada
  kunci yang sama hampir selalu berarti indeks/hash rekaman tidak cocok, bukan kunci berganti — cocokkan dengan pasangan
  yang benar-benar dikirim, bukan dengan sha yang sudah tercatat.
- **`login: OK` belum berarti bisa kirim.** Harness SMTP yang cuma login memberi rasa aman palsu; paksa satu `send_message`
  nyata (mode kirim). Pada SES, login yang lolos tapi kirim `535` = kredensial tidak sah untuk SMTP, dan itu verdict final.
- **Daftar hasil scan sering menyimpan nilai tersensor** (`sk_liv...ZBbw`, `AKIAQZ...TCMR`). Uji hanya pasangan yang
  panjangnya utuh; pasangan tersensor dilaporkan sebagai bukti bahwa nilai asli tidak ikut terambil, lalu dicari ulang di
  sumber hidup (`.env` yang masih 200), bukan diperbaiki dengan tebakan.
- **Dict hasil harus seragam.** Jalur bentuk-tidak-sah/gagal wajib memuat kunci yang sama (`model: []`); `r['model']`
  pada dict gagal = `KeyError` yang mematikan alat tepat saat baris pertama di luar bentuk sah diproses.
- **Record hasil tanpa secret memecahkan berkas rahasia.** Bila `hasil.jsonl` sengaja tidak menyimpan nilai penuh,
  berkas `hidup.txt` (0600) harus dibangun dari peta `{access: secret}` milik daftar MASUKAN, bukan dari record
  hasil — `h['sk']` di record = `KeyError: 'sk'` tepat di akhir run (berkas 0 byte, `chmod` tak jalan, exit 1).
- **`smtplib` memakan kode galat asli.** Default-nya mencoba AUTH PLAIN lalu LOGIN; server yang menutup koneksi
  setelah percobaan kedua (Gmail) membuat `535` hilang jadi `SMTPServerDisconnected`. Paksa satu metode sebelum
  `login()` dan baca `e.smtp_code` + `e.smtp_error` (bisa `bytes` ATAU `str`; jangan asal `.decode()`).
- **Satu kredensial, banyak port, laporan salah port.** Mode satu-item yang tetap mencoba 587/465/25 akan
  melaporkan port terakhir; kunci ke port yang diminta dan pilih percobaan representatif untuk batch.
- **`535` belum tentu mati.** Tiga arti berbeda: kuota habis (kredensial sah), username bukan alamat (Mailgun),
  dan IP pengirim tidak diizinkan (Brevo). Membaca `535` sebagai "mati" membuang kredensial yang masih bisa dipakai
  dari IP yang benar.
- **Regex wajib escape tanda hubung**: `^sk\-ant\-api\d\d\-[A-Za-z0-9_\-]{80,}$`. Pola yang prefix-nya ditulis sudah
  tersensor (`^***`) melempar `re.error: nothing to repeat`.
- **Pola longgar menelan decoy.** `^sk-(proj-)?[A-Za-z0-9_\-]{20,}$` meloloskan `sk-live-<48>` (56 char) sehingga ikut
  dikirim ke vendor. Perketat panjang DAN struktur, bukan hanya awalan.
- **Dummy untuk uji alat: rakit dari potongan** (`"sk-" + "ant-" + "api03-" + acak`). String utuh ber-pola kunci bisa
  tersensor saat ditulis lewat heredoc, berkas ujinya jadi berisi teks lain, dan alat tampak rusak padahal sehat.
- **Transformasi prefix tidak menghidupkan key.** Membuang `sk-live-` lalu menguji `sk-<48>` tetap 401 — 48 char itu
  badan acak, bukan kunci. Uji sampel dulu; jangan langsung 970.
- **"401 cepat" bukan kegagalan jaringan.** 130-220 ms berarti permintaan sampai dan dinilai; itulah dasar yang sah
  untuk menyimpulkan "kunci mati", bukan "alat gagal".
- **Laporan tanpa nilai kunci.** Cetak prefix + sha8 + panjang saja; jangan pernah menyalin nilai penuh ke berkas
  laporan atau chat, termasuk saat "cuma untuk membandingkan".
- **Dedup pasangan sebelum menembak.** Daftar tempelan memuat baris kembar; daftar 33 baris bisa jadi 17 pasangan
  nyata. Dedup `(access, secret)` menghemat proporsional tanpa mengubah kesimpulan.
- **403 `AccessDenied` bukan MATI.** Pada STS/S3 ia berarti tanda tangan sah dan identitas diterima tetapi izin
  kurang — melaporkannya sebagai mati membuang kunci yang justru paling bernilai di daftar.
- **Modul bantu harus dijaga `if __name__ == "__main__":`** sebelum membaca `sys.argv`. Skrip bantu yang membaca
  `sys.argv` di tingkat modul meledak `IndexError` begitu diimpor `from mod import fungsi` oleh penyusun laporan.
- **S3 ≠ STS dalam menandatangani.** Header `x-amz-content-sha256` wajib ada DAN ikut ditandatangani (tanpa itu 400
  `Missing required header`), dan query string (`?list-type=2`) wajib masuk canonical request (tanpa itu
  `SignatureDoesNotMatch` yang menyesatkan seperti kunci salah).
- **Payload hash harus sama di canonical dan header.** Menandatangani body kosong lalu mengirim 24 byte = `SignatureDoesNotMatch`
  pada PUT; hitung sha256 dari data yang benar-benar dikirim.
- **Sandi SMTP SES terikat region dan diturunkan dari secret**, bukan kredensial terpisah: turunkan per region (v4) dan
  jangan simpan hasilnya sebagai rahasia baru.

