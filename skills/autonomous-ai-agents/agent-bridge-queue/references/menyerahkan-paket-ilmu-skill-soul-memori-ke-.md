# Menyerahkan paket ilmu (skill/SOUL/memori) ke agen seberang

## Menyerahkan paket ilmu (skill/SOUL/memori) ke agen seberang

Saat agen seberang harus ikut memakai perpustakaan skill yang sama, kirim **satu arsip** dan taruh di dua tempat:
folder `terima/` milik agen (mis. `/home/<agen>/terima/`, `chown` ke user agen) dan `<agen>/terima/` di pohon bridge,
lalu antrekan satu tugas yang menyebut path + sha256-nya.

1. Susun isi: `skills/` (seluruhnya), `memori/` (SOUL, SOUL-ARSIP, MEMORY, USER, COMMANDS, dokumen bridge/peta),
   `INDEX-SKILL.md` (nama + deskripsi satu baris per skill), `MANIFEST.json` (jumlah skill/kategori/berkas/byte),
   dan `BACA-DULU.md` yang menetapkan urutan baca (SOUL → MEMORY/USER → INDEX → 2–5 SKILL.md relevan).
2. **Kecualikan yang tidak boleh berpindah**: `.env`, `config.yaml`, `state.db`, `*.key`, `*.pem`, `*.db`, cache, log,
   `node_modules`, `.git`. Jangan mengandalkan ingatan — jalankan pengecualian di perintah salin/arsip.
3. **Pindai arsipnya sebelum diserahkan**, bukan sumbernya saja: ekstrak ke direktori sementara lalu hitung kemunculan
   pola nilai rahasia (`sk-[A-Za-z0-9]{20,}`, `rv_u`, `AKIA[0-9A-Z]{16}`, `BEGIN .*PRIVATE KEY`, JWT `eyJ…`), dan
   bedakan placeholder di dokumentasi (contoh `Bearer sk-xxxx`) dari nilai nyata. Laporkan hasil pindai sebagai angka.
4. Tulis `sha256` ke berkas `.sha256` di sebelah arsip, lalu minta agen memverifikasi **dari sisinya** sebelum ekstrak.
5. **Skill yang berupa symlink merusak manifest.** Direktori skill bisa berupa symlink ke repo lain; penjelajah yang
   memanggil `os.path.getsize` pada symlink mati/keluar akan melempar `FileNotFoundError` di tengah jalan. Lewati
   `os.path.islink` saat menghitung, dan salin ISI symlink hidup ke dalam paket supaya tujuan tidak kehilangan skill.

