# Audit 9 baris + aturan Akun X cepat (versi terbaru)

## Audit 9 baris + aturan Akun X cepat (versi terbaru)
- Audit sekarang **maksimal 9**: baris **"Token Program" DIBUANG** (SPL klasik vs
  Token-2022 hampir selalu hijau; perluasan berbahaya sudah ditangkap pengaman
  lain). Perluasan yang mencurigakan tetap dicatat sebagai keterangan
  (`t22_bahaya`/`t22_ringan` di dict), jadi tidak ada informasi yang hilang.
  `CEK_MAX = 9`; daftar: Mint Authority, Freeze Authority, Kreator, LP Ratio,
  Likuiditas, DEX Paid, Holders, Website, Akun X.
- **Akun X tanpa cek bio/twit** (terlalu lambat: satu unduhan daftar twit + satu
  kunjungan browser per koin). Aturan sekarang pakai dua data murah:
  `umur <= X_BARU_HARI (60 hari)` + **belum pernah dipakai CA lain** -> ✅;
  umur lebih tua tapi belum dipakai -> ❔ netral (jangan dihukum, jangan
  dihijaukan); handle sudah dipakai CA lain -> ❌. Kunci `x_hijau_tua` di dict
  data menyalakan hijau untuk akun lama tanpa mengubah kode. Bio tetap dibaca
  karena ikut gratis di profil (jadi keterangan 🔥 saja).
- **JEBAKAN: `len(d.get("x_pakai"))` / `len(d.get("domain_pakai"))` MELEDAK**
  kalau nilainya ANGKA (dari basis data) bukan DAFTAR (dari scanner) —
  `TypeError`, dan koin itu kehilangan SELURUH nilai auditnya. Pakai `_jml(v)`
  yang menerima angka maupun daftar.

