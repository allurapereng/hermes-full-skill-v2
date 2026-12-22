## 7. Checklist "ini game, bukan gambar"

Empat bukti yang dibaca juri (dan yang dibaca orang yang menilai cepat):

- [ ] **Keadaan mulai**: layar judul dengan satu kalimat cara main + tombol/enter.
- [ ] **Sedang main**: HUD hidup (skor/waktu/nyawa berubah), ada gerak.
- [ ] **Keadaan akhir**: menang atau kalah, dengan **satu baris hasil**
      ("Skor 1.240 · 3 gelombang" / "Kalah di ronde 4").
- [ ] **Sampul** = tangkapan pertama menurut nama, memperlihatkan permainan
      sedang berjalan (bukan layar judul kosong).

`game_smoke.py` membuktikan bagian mekanisnya: kanvas tidak kosong, piksel
berubah antar jepretan (sim jalan), fps wajar, 0 galat JS.

