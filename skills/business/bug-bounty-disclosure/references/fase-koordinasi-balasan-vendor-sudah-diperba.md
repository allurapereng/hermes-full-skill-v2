# Fase Koordinasi — balasan vendor, "sudah diperbaiki", dan minta akses

## Fase Koordinasi — balasan vendor, "sudah diperbaiki", dan minta akses

Setelah laporan terkirim, vendor biasanya balas. Tiga pola yang sering muncul, plus cara
menanganinya:

**1. Vendor bilang "confirmed and fixed" → uji ulang, dan uji SAMPAI SEMUA jalur tulis.**
Perbaikan biasanya dipasang di jalur yang mereka sebut (biasanya form create), sementara
jalur lain ke data yang sama (edit, delete, import, API) tetap terbuka. Selalu uji invarian
yang sama di create + edit + delete + import. Contoh nyata (Quarterwise, 2026-09): cek
kategori bertahan di add DAN edit, pengecekan relasi jumlah (`withheld < rent`) hanya di
create — lewat edit jumlahnya diterima, dan menghapus entri induk meninggalkan entri
turunan sebagai yatim (orphan) yang masih dihitung. Ini kelas temuan yang **paling dihargai
vendor** karena menutup perbaikan yang baru mereka rilis — dan tetap lacak sebagai Low kalau
memang self-scoped. Detail teknis Server Action ada di `nextjs-server-actions-audit`
(§ "Verifying a vendor's fix — and where fixes leak").

**2. Kalau framing kita yang salah → terima koreksinya secara eksplisit dan tulis itu di
balasan.** Jangan diam-diam diam atau membela klaim yang keliru; sebut bagian yang salah,
sebut yang benar menurut mereka, dan lanjut. Ini yang bikin vendor merekam temuan kita
sebagai kredit, bukan sebagai noise.

**3. Draft balasan = reply, bukan email baru. Threading porte-parole gampang salah.**
Jangan pilih pesan thread hanya dari "pesan terbaru dari domain program" — email
transaksional dari domain yang sama (contoh nyata: *"Security alert: Your password was
changed"*, *"Your <produk> code is 123456"*) akan membajak `In-Reply-To` dan draft kita
nyempil di thread yang salah. Pilih dengan **subject/kata kunci topik laporan**
(mis. cocokkan "validation gap" / judul laporan), lalu ambil Message-ID dari pesan itu
untuk `In-Reply-To` + `References`.

Aturan teknis saat menyiapkan draft via IMAP (append ke folder Draf, flag DRAFT, `X-Unsent: 1`):

```
[ ] Idempotent — script boleh dijalankan berkali-kali: hapus dulu draft yang KITA buat
    sebelumnya (kenali dari subject 'Re: <topik laporan>' yang kita generate), baru append
    yang baru. Jangan sampai mailbox numpuk draft kembar.
[ ] JANGAN hapus draft lain yang bukan buatan kita (mis. draft laporan awal yang user
    simpan sendiri) — cukup sebutkan keberadaannya ke user.
[ ] Verifikasi setelah append: ambil kembali draft-nya, cek To, Subject, In-Reply-To,
    daftar lampiran, dan panjang body. Jangan lapor "draft siap" tanpa verifikasi ini.
[ ] Isi klaim yang benar-benar faktual. Kalau di draft kita menulis "akun sudah terdaftar"
    padahal belum, ubah jadi kalimat yang benar di dua kondisi ("saya sedang membuat
    akunnya saat mengirim ini").
```

**4. Kalau vendor menawarkan akses (plan Pro / akun uji / 30 hari), jawab dengan alamat
akun yang tepat + daftar area yang akan diuji + patuhi batasannya secara tertulis.**
Contoh batasan yang harus dikutip balik di email: "jangan sambungkan akun pajak/pihak
ketiga, jangan submit apa pun ke sana". Catat juga apa yang jadi gate: kalau fitur
tambahan itu satu-satunya cara menembus permukaan yang belum diuji, siapkan harness uji
DULU supaya begitu akses turun tinggal dijalankan.

**5. Kalau triager menunjuk satu endpoint dan bilang "bikin report terpisah + demonstrasi
konkret, mungkin eligible" → bikin dokumen STANDALONE yang menjawab persis pertanyaannya.**
Jangan kirim versi tambahan dari laporan lama. Yang mereka minta:

```
[ ] Berdiri sendiri — bukan "addendum v4", bukan "updated version". Judul & isi fokus 1 endpoint.
[ ] BAGIAN 2 = demonstrasi konkret itu sendiri: tabel beberapa tenant BERBEDA, menampilkan
    nilai yang benar-benar dikembalikan ke pemanggil TANPA auth (secret ditulis prefix+length,
    respons mentah masuk evidence bundle).
[ ] Jawab istilah yang MEREKA pakai, secara eksplisit. Kalau mereka bilang "across tenants",
    bedakan dua tafsirnya: (a) data milik SEMUA tenant bisa dibaca = biasanya BENAR &
    terbukti; (b) tenant A bisa baca config tenant B = biasanya SALAH. Laporkan (a),
    nyatakan (b) sudah diuji dan gagal, dan minta mereka menilai atas dasar itu.
[ ] Tambahkan kalimat biaya-panen ("1 GET per hostname, dari daftar yang sudah publik di
    certificate transparency") — itu pembeda antara "config satu tenant bocor" dan
    "config SEMUA tenant bocor".
[ ] Bab "yang TIDAK bisa saya lakukan" ditulis terang-terangan. Ini yang mencegah triager
    menutup laporan sebagai "tidak reproducible" saat tes cross-tenant mereka sendiri gagal.
[ ] Sebutkan kelas mereka sendiri di badan email (mis. "CWE-200 + CWE-306, sesuai kelas
    information-exposure / missing-authentication").
```

**6. Draft email baru dibuat SETELAH ada temuan yang dikonfirmasi — bukan sebelumnya.**
Aturan user (2026-09-30): *"draft kalau ada temuan aja, kl gkad deepdive lagi, pastikan bukan
cm curl tp semua tools dipakai."* Terjemahannya:

- Belum ada temuan untuk kelas yang diminta → **jangan siapkan deliverable apa pun**; lanjut
  gali dengan toolset penuh (bukan cuma curl), dan tutup gap yang belum jalan.
- Sudah ada temuan → baru siapkan draft, dan **ganti** draft lama kalau ada (jangan menumpuk).
- Kalau ternyata dokumennya berubah lagi setelah gali lebih dalam, **perbarui draft yang sama**
  (hapus yang lama, append yang baru) — jangan tinggalkan dua draft dengan subjek mirip.
- Selalu tutup dengan pernyataan eksplisit: belum dikirim, folder + uid, lampiran + ukurannya.

---

