# KILL FAST RULES

## KILL FAST RULES

The goal is to QUICKLY disqualify bad leads so you hunt real bugs:

1. **5-minute rule**: If you can't fill in Q1's template in 5 minutes → move on
2. **Precondition count**: More than 2 preconditions simultaneously required → kill it
3. **Impact test**: "What does attacker walk away with?" — if nothing tangible → kill it
4. **Admin bypass**: "Admin can do X" is NEVER a bug → kill it immediately
5. **Design doc test**: If it's documented behavior → kill it immediately
6. **Rabbit hole signal**: 30+ min on Q6 with no reproducible PoC → kill it immediately
7. **Prerequisite trace (wajib untuk kandidat hasil mesin/audit kode)**: "handler X tidak meminta persetujuan/izin" sering SALAH —
   penjaga (`ensurePermission`, `requireAuthorizedAccount`, `hasUnlockSession`, `ensureApproved*`) dipanggil beberapa baris di
   bawah header fungsinya. Buka fungsi itu UTUH dan kutip pemanggilnya; kalau penjaganya ada, kandidat mati di situ.
8. **Neighbour comparison**: di berkas/kelas yang sama, cari jalur sejenis yang MEMANG memunculkan gerbang (prompt, konfirmasi,
   cek izin). Satu jalur memanggil, jalur lain tidak = bukti niat (kandidat hidup). Semua jalur sejenis juga tidak memanggil =
   desain, bukan celah. Tanpa pembanding ini, "tidak ada prompt" hanya asumsi.
9. **Buktikan kepemilikan sebelum klaim "pihak ketiga / di luar kendali vendor"**: resolusi `CNAME` → `<nama>.pages.dev`
   (proyek hosting vendor), `NS`, dan RDAP. Host dengan nama domain berbeda dari brand sering tetap milik vendor →
   klaim "origin/domain pihak ketiga" atau takeover gugur, dan menaikkannya hanya menghasilkan Informative.
10. **Tulis plafon dampak apa adanya.** Kandidat yang tidak punya jalur kehilangan dana/data ditulis "plafon Low/Medium" +
   kelasnya (consent-boundary, misrepresentasi UI), bukan High. Plafon yang dilebihkan membuat triager menurunkan seluruh
   laporan; "0 temuan High/Critical + alasan per kandidat" lebih bernilai daripada daftar kandidat yang dibesar-besarkan.
11. **Uji reproduksi ≠ paparan (exposure trace).** Tes yang memanggil API pustaka langsung membuktikan PRIMITIF-nya salah,
   bukan bahwa ada jalur produksi yang menerima masukan penyerang. Sebelum menulis laporan: daftarkan pemanggil produksi
   (`grep -rn "<fn>(" --include=*.{rs,go,ts,js} . | grep -v "/tests/\|_test\.\|#\[cfg(test)\]"`), baca siapa yang
   memasok argumennya, dan pertahankan kandidat HANYA bila ada pemanggil yang meneruskan byte dari jaringan/peer/pengguna.
   Pemanggil yang membangun sendiri datanya (attestation lokal, kunci sendiri, konstanta config) = minimal informative:
   catat di ledger beserta alasannya, jangan kirim.
12. **Parameter keamanan: siapa yang memilihnya?** Batas/soundness yang dihitung dari variabel yang salah (nilai diiklankan
   vs nilai efektif setelah clamp) hanya temuan bila parameter itu dipilih penyerang (header proof, permintaan, config dari
   wire). Bila pemanggil memakai konstanta miliknya sendiri → tulis sebagai hardening, dan katakan begitu. Periksa juga
   saudara "relaxed" (`*_relaxed`, `*_at_any_strength`, `verify_unsafe`): hanya temuan bila kode produksi memanggilnya —
   tes di dalam crate sering meng-alias (`use ... verify_relaxed as verify`) sehingga grep nama ketat maupun longgar
   sama-sama salah baca.
13. **Validasi alat dengan korpus positifnya sendiri.** Sebelum mempercayai "senjata bersih": jalankan korpus positifnya
   (kontrak exploit resmi repo, KAT NIST, CVE lama) dan pastikan alat MENOLAK semuanya. Alat yang tidak menolak korpusnya
   sendiri = alat rusak; alat yang menolak segalanya = bunyi palsu. Baru setelah itu uji varian buatan sendiri, dan untuk
   setiap varian yang LOLOS tulis dulu alasan desainnya (janji bahasa, cara sah yang disediakan bahasa itu) sebelum
   menyebutnya celah.
14. **Audit revisi yang DIPAKAI pemakai, bukan HEAD.** Library/kontrak sering dipakai sebagai dependensi yang di-pin
   (`Cargo.toml`/`go.mod` dengan `rev=`/`git=`, submodule, alamat terdeploy) dan build log membocorkan revisinya.
   Jalankan `git diff --stat <rev-pin> HEAD` sebelum mengklaim apa pun: diff yang hanya menyentuh CI/dependabot/lockfile
   = temuan HEAD berlaku pada yang dikirim (tulis sebagai bukti); ada berkas kode yang berbeda = audit di rev pin dan
   jangan mengutip baris HEAD. Satu kalimat triager ("revisi itu tidak kami pakai") mematikan laporan yang tidak lewat
   gerbang ini. Catat rev pin itu di berkas temuan supaya sesi berikutnya tidak mengulang pengecekan.

---

