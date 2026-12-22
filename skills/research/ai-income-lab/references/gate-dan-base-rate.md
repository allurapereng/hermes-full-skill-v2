# Gate kelayakan platform + base rate

Dipakai SEBELUM menulis brief untuk play berbasis platform (AI training, marketplace kerja,
program afiliasi, bounty berplatform). Tujuannya: membunuh play yang tidak bisa diuangkan
dari negara operator, dan menjaga plafon brief tetap di dalam distribusi nyata.

## 1. Gate kelayakan dibaca dari halaman RESMI platform, bukan dari artikel agregator

Urutan yang benar: pilih play → **cek gate** → baru tulis brief. Kalau tidak, riset berhari-hari
bisa mati oleh satu kalimat di syarat pendaftaran.

Halaman yang harus dibaca (sebutkan URL + tanggal baca di brief):

| Platform | Halaman gate | Isinya |
|---|---|---|
| Mercor | `mercor.com/supported-countries/` · `talent.docs.mercor.com/policies/supported-countries` | daftar negara didukung + provider pembayaran (Stripe Connect / Wise) |
| Mindrift / Toloka | `mindrift.ai/legal/eligibility-and-geographic-restrictions` · FAQ | dua daftar: yurisdiksi sanksi DAN "belum didukung karena operasional" (KYC/pembayaran) |
| Outlier / Scale AI | `outlier.ai/legal/flexible-working-guidelines` | tabel negara tempat boleh bekerja + rail pembayaran (PayPal/Airtm/ACH) |

## 2. Batas PLATFORM ≠ batas ROLE — jangan salah laporkan

Banyak listing membatasi residensi (mis. "Lawyers — USA, UK, Canada") sementara platformnya
menerima negara operator. Melaporkan batas satu role sebagai "platform dilarang untuk negara kita"
membunuh brief yang sebenarnya hidup. Cek selalu: apakah kalimat pembatas itu ada di halaman
**negara didukung** atau hanya di **deskripsi satu lowongan**.

## 3. Rail pembayaran adalah gate tersendiri

Negara terdaftar belum berarti bisa dibayar: butuh rail yang jalan di negara itu (Stripe Connect,
Payoneer, PayPal, Airtm). Tulis di brief: rail mana, apa syaratnya (rekening atas nama sendiri,
nama harus sama dengan akun), dan berapa lama payout pertama (ada platform yang menahan 7 hari).

## 4. Larangan yang tidak boleh dilewati

Platform-platform ini **melarang VPN/proxy/pemilihan negara palsu**; akun dibuat begitu akan
ditutup dan pembayaran hangus. Jadi: kalau negara operator terdaftar → daftar biasa, tidak perlu
akal-akalan. Kalau TIDAK terdaftar → tulis gate tertutup apa adanya, jangan tawarkan jalan pintas.
Konsekuensi praktis: satu akun per orang, identitas asli, dokumen harus cocok dengan nama akun.

## 5. Base rate — penyaring plafon yang tidak boleh dilewatkan

Sebelum menulis plafon di brief, bandingkan dengan base rate populasinya:

- Populasi startup Stripe-verified (ribuan sampel): **median revenue ≈ $169/bulan**; subset proyek AI ≈ $156.
- Proyek yang dibangun tanpa audiens: median ≈ $2.000/bulan vs yang punya audiens ≈ $40.000/bulan.
- Waktu ke >$10k MRR: median ≈ 10 bulan dan jarang dikerjakan solo.
- Post-mortem kegagalan 2026 banyak menyalahkan dua hal: **produk diserap model/AI** dan **ketergantungan API upstream** (vendor menutup fitur → play mati dalam semalam).

Aturan praktisnya: play yang menjanjikan >$1.000/bulan dalam <2 bulan tanpa audiens yang sudah ada
atau tanpa jasa ke manusia **di luar distribusi** — potong atau turunkan plafonnya ke angka median
populasi, dan tulis alasan penurunannya.

## 6. Tarif platform: plafon ≠ tarif nyata

Untuk brief platform (AI training, red-teaming, anotasi):

- Ambil plafon yang **diterbitkan platform** ("up to $X/hr", task-paid maximum).
- Cari minimal **satu angka efektif dari kontributor nyata**; tarif efektif sering 40-70% di bawah plafon
  karena kuota waktu, pembayaran onboarding, atau task yang jarang muncul.
- Tulis di brief: plafon, tarif efektif, dan rail pembayaran — jangan pernah pakai plafon sebagai rencana.
- Aturan kerja yang mengikutinya: jangan bergantung pada satu platform ("no single queue is an income"),
  catat $/jam efektif per platform mingguan, dan pindahkan waktu ke platform tertinggi.
