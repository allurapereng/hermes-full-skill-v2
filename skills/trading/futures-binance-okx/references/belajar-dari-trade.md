# Mesin belajar: trade → ilmu → parameter

Modul ini dipasang pada bot uji (`uji/belajar.py`) dan dipanggil dari penutupan posisi. Tujuannya: setiap hasil
(menang atau kalah) mengubah **perilaku** bot, bukan hanya menambah catatan.

## 1. Bentuk berkas ilmu
```json
{
  "versi": 3,
  "trades_dianalisis": 24,
  "stats": {
    "per_koin": {"ZEC": {"n": 2, "win": 0, "wr": 0.0, "avg_r": -1.06, "r_sum": -2.12}},
    "per_arah": {"short": {"n": 12, "win": 4, "wr": 33.3, "avg_r": -0.08}},
    "per_skor": {"skor >70": {"n": 6, "win": 3, "wr": 50.0, "avg_r": 0.31}},
    "per_rsi":  {}, "per_atr": {}, "per_jam": {}, "per_sebab": {}
  },
  "pelajaran": [{"ts": "...", "tipe": "hindari|perkuat|blokir|adaptasi|upgrade", "teks": "...", "bukti": {}}],
  "adaptasi": {"min_skor": 30, "blocklist": {"ZEC": {"sejak": "...", "alasan": "2 trade 0 menang"}},
               "arah_block": [], "margin_factor": 1.0},
  "upgrade_log": [{"versi": 3, "ts": "...", "alasan": "20 trade dianalisis · WR total 35%"}]
}
```

## 2. Bucket dan ambang
| Bucket | Definisi |
|---|---|
| skor | abs(komposit): 25–40 · 40–55 · 55–70 · >70 |
| RSI | <30 · 30–45 · 45–60 · >60 |
| ATR | <1% · 1–2% · 2–4% · >4% |
| jam | 00–05 · 06–11 · 12–17 · 18–23 UTC |
| arah | long / short |
| koin | simbol dasar |

| Pemicu | Aksi |
|---|---|
| bucket ≥3 trade, WR ≤33% | pelajaran `hindari` + (skor rendah) `min_skor += 5` (maks 60) |
| bucket ≥4 trade, WR ≥60% | pelajaran `perkuat` |
| koin ≥2 trade, 0 menang | `blocklist[koin]` |
| arah ≥10 trade, WR <25% | `arah_block` |
| tiap 10 trade | `versi += 1` + `upgrade_log` |

Pelanggaran halus yang harus dijaga: jangan memblokir arah dari 3 trade (noise), dan jangan menaikkan ukuran
(`margin_factor`) hanya karena beberapa menang berturut — ukuran naik hanya bila WR terbukti di atas ambang W_BE.

## 3. Algoritma penulisan pelajaran
1. Hitung ulang bucket dari trade yang baru ditutup (bukan menyimpan agregat terpisah yang bisa basi).
2. Susun daftar pelajaran baru.
3. **Hapus pelajaran lama yang kuncinya sama** (kunci = teks sebelum `:`) lalu tambahkan yang baru — angka harus segar,
   tidak menumpuk dua versi untuk bucket yang sama.
4. Simpan maksimum ~80 pelajaran terakhir (potong yang paling lama).
5. Tulis ulang skill hasil generate agar sesi berikut bisa membacanya.

## 4. Uji tanpa mengotori data asli
```python
import importlib.util as u, os
sp = u.spec_from_file_location("belajar", "/root/TRADE/uji/belajar.py")
m = u.module_from_spec(sp); sp.loader.exec_module(m)
m.ILMU = "/tmp/ilmu-uji.json"
m.SKILL_DIR, m.SKILL, m.REF = "/tmp/skill-uji", "/tmp/skill-uji/SKILL.md", "/tmp/skill-uji/references/x.md"
for t in trades_sintetis:
    d = m.catat_trade(t)
print(d["versi"], len(d["pelajaran"]), d["adaptasi"])
```
Verifikasi yang diharapkan: muncul `blokir` untuk koin 2× kalah, `hindari` untuk bucket lemah, dan `adaptasi.min_skor`
naik. Kalau tidak muncul, periksa `ctx` trade (tanpa `skor`/`rsi`, bucket jatuh ke default dan pelajaran jadi salah alamat).

## 5. Isi seksi panel "Ilmu Trading"
- Kartu: versi ilmu · trade dianalisis · win rate · jumlah pelajaran · `min_skor` aktif · koin diblokir · arah diblokir.
- Tabel **pelajaran terbaru** (tipe berwarna: `perkuat` hijau, `hindari`/`blokir` merah, `adaptasi`/`upgrade` netral).
- Tabel **statistik per konteks** (Arah, Skor, RSI, ATR, Jam, Koin → n, menang, WR, avg R).
- Tabel **upgrade strategi** (versi, waktu, alasan).
- Sumbernya rute `GET /trade/ilmu`; halaman menyegarkan tiap 30 detik agar pelajaran baru langsung terlihat setelah TP/SL.

## 6. Hubungan dengan reset uji
Reset `state.json` + `histori.jsonl` **tidak** menghapus `ilmu.json` secara otomatis. Putuskan eksplisit:
kalau reset dimaksudkan “mulai bersih”, arsipkan juga `ilmu.json` dan mulai dari v1; kalau tidak, bot akan membawa
blokir koin dari rezim parameter lama ke rezim baru — hasilnya bot diam tanpa alasan yang terlihat di panel.
