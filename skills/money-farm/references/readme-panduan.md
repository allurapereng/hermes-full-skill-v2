# money-farm — cara menjalankan

1. Isi `SOUL.md`: {OWNER}=paijo, amplop harian $20, MAX_ACTIVE 3 (sudah terisi).
2. Kredensial → secret manager / file 0600, bukan file teks biasa.
3. Harian: pagi → `scripts/mf.sh spend 20 0 "isi amplop"`.
4. Hermes: `use skill money-farm` lalu perintah "jalankan Tahap 0–3 hari ini, maksimal 3 audit, laporkan".
5. Setelah ada kandidat: review kartu → setujui → `mf.sh status <domain> approved` → buat skill turunan → baru eksekusi.
6. Eksekusi dibatasi `SOUL.md`. Loss limit kena = berhenti yang berbiaya.
7. Mingguan: `mf.sh report` → promosikan yang net positif, `killed` yang mandul.
