## Paket berupa DOKUMEN yang ditempel (bukan repo/ZIP)

Operator sering menempel satu dokumen panjang berisi banyak skill sekaligus (blok berpagar `markdown`, plus patch
SOUL, kadang satu blok memuat dua header `# SKILL:`). Jangan meringkas isinya — dia minta **verbatim**.

1. Simpan dokumen ke berkas dulu (pesan Telegram tersimpan di `~/.hermes/cache/documents/doc_*.txt`).
2. `python3 scripts/split_fenced_skills.py <doc.txt> "/root/TRADE/<paket>"` → satu berkas per skill, nama dari
   `# SKILL: <nama>`; blok SOUL jadi `SOUL-PATCH.md`; blok berisi dua header dipecah otomatis.
3. **Cocokkan jumlah**: hitung `# SKILL:` di sumber vs jumlah `.md` hasil. Selisih = blok yang tidak tertangkap
   (biasanya karena pagar 3 vs 4 backtick, atau header memakai `##`).
4. Baru bangun lapisan atasnya: `SKILL.md` umbrella (ringkas + When to Use + peta ke `references/`), `README.md`
   (peta + status pemasangan + kebenaran jujur), `params.yaml`/config, dan engine/skrip yang menjalankan isinya.
5. Kalau ingin masuk pustaka: daftarkan SATU skill umbrella dengan `references/` di-symlink ke folder proyek —
   jangan membuat 12 skill sempit yang isinya salinan dokumen yang sama.

Pitfall khusus jalur ini:
- **Jangan menulis hasil pecahan ke `~/.hermes/skills` langsung.** Folder proyek dulu (bisa di-review operator), baru
  satu umbrella + symlink. `skill_manage write_file` menolak path yang keluar dari direktori skill (symlink = escape).
- **Blok berpagar bersarang** (dokumen berisi contoh kode berpagar di dalam blok skill) membuat regex pertama berhenti
  di pagar dalam — pakai pagar 4 backtick untuk blok luar dan verifikasi ukuran tiap berkas (yang terpotong jauh lebih kecil).
- **Satu blok berisi dua skill** adalah pola nyata; tanpa pemecahan, skill kedua hilang tanpa error dan baru ketahuan
  saat operator menyebut nama skill yang tidak ada.

