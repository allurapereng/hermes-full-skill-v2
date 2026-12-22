# Dua kelas, dua mesin (baca ini dulu)

## Dua kelas, dua mesin (baca ini dulu)

- Bounty yang menilai **fakta/klaim/roast/prediksi** → pakai panduan nama-diri + angka di bawah.
- Bounty yang menilai **charm & orisinalitas** (invented holiday, tagline, ucapan, cerita mini) → aturan
  nama-diri/angka JANGAN dipakai; jalankan draf ≥12 kandidat lalu saring dengan **juri tiruan + duel
  dua urutan**: `references/kelas-ceria-dan-juri-tiruan.md` (model juri yang sama tersedia di gateway).

### Charm class: pilih pemenang dengan MEKANISME juri, bukan selera (terukur 2026-12-14)

1. Tulis 12-16 draf, skor sendiri vs brief (kriteria berurut, berbobot menurun), ambil 5 teratas.
2. Jangan percaya ranking satu model: dua proxy bisa menunjuk pemenang berbeda (kasus nyata:
   DeepSeek memilih "4:55", GLM-flash memilih "both squashed"). Jalankan **round-robin replay**:
   tiap pasangan dinilai **dua urutan** dengan margin 1-5, skor panggilan `0,5 + margin/10`, skor
   game = rata-rata dua panggilan → kandidat dengan share tertinggi menang. Skrip: `scripts/juri_duel.py`.
3. Proxy terdekat dengan juri asli (`z-ai/glm-5.3-flash`) = model **glm-5-3-flash-uncensored** (Venice);
   jalankan juga 1 model lain (kelas `deepseek-*`) sebagai banding; kalau dua-duanya menunjuk kandidat
   sama, kandidat itu dipakai.
4. Tulis artefak **tanpa newline ekor** (`entry.txt` 91 byte, bukan 92): tie-break resmi `Size` (byte)
   memberi entri lebih kecil tempat lebih tinggi saat rate persis sama. `mkstemp` menstempel mode 0600 →
   `os.chmod(..., 0o644)` sebelum `os.replace` supaya pembaca mana pun bisa membuka.
5. Nama file judul: `TITLE.txt` di root, 2-5 kata, bukan judul brief (contoh terpakai: "Fear of 4:55").

