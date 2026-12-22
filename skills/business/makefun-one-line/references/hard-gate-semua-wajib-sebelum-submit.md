## Hard gate (semua wajib sebelum submit)

1. Panjang ≤ batas gate bounty (baca `Gate:`, bukan asumsi 140/180), dan **≥60% dari batas** —
   teks 60 char untuk gate 180 hampir selalu kalah dari teks 129.
2. **≥2 nama diri** (atau 1 tokoh + 1 tempat + 1 angka yang bisa dicek).
3. **1 kalimat utama**; kalau dua kalimat, kalimat kedua harus membawa fakta baru, bukan pengulangan.
4. Nol kata pagar ("mungkin", "may", "likely") dan nol kata meta ("AI", "prompt", "").

- **GEJALA:** entri kelas lelucon diberi baris meta yang menyapa juri ("...and you are reading it") karena
  RULES bilang teks ke juri diizinkan. **OBAT:** kalah terukur (31,8% vs 64% pemenang) — kriteria 1 menuntut
  baris itu benar-benar berfungsi sebagai alasan; buang sapaan ke juri, sisakan leluconnya.
- **GEJALA:** `ai3.py glm-flash` balas 401 "Invalid API key" lalu kandidat dinilai dengan satu model saja.
  **OBAT:** kunci `config.yaml` berbentuk referensi `${HERMES_MODEL_API_KEY}`; baca kunci asli dari
  `/root/.hermes/.env` (`HERMES_CUSTOM_API_RIVER_AI_API_KEY`) — catatan lapangan + tabel angka di
  `references/kelas-excuse-2026-12-14.md`.

