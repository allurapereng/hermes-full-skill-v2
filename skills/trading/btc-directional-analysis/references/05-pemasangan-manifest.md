# 05 — Pemasangan (manifest, cron, output, fallback)

## Struktur
```
analisa bitcoin/
├── SOUL.md              persona Hermes-BTC
├── SKILL.md             mesin btc-directional-analysis v2
├── manifest.json        definisi agent: soul, skills, cron, output, fallback
├── panel/
│   ├── data_btc.py      pengumpul data (OKX + Yahoo) → panel/last_btc.json
│   └── jalan.sh         loop refresh tiap 4 jam (PM2: btc-panel)
├── laporan/             arsip laporan harian
├── references/          01 mesin skor · 02 sumber data · 03 penjaga bias · 04 mode gagal · 05 pemasangan
└── templates/laporan-btc.md
```

## Manifest (ringkas)
```json
{
  "agent": "hermes-btc",
  "soul": "/root/TRADE/analisa bitcoin/SOUL.md",
  "skills": ["btc-directional-analysis"],
  "cron": ["0 7 * * *", "0 16 * * *"],
  "output": "/root/TRADE/analisa bitcoin/laporan/btc-{date}.md",
  "fallback": "label NETRAL bila data tidak lengkap"
}
```

## Pemasangan di Hermes (VPS ini)
1. Skill sudah terdaftar: `trading/btc-directional-analysis` (kategori `trading`), dengan `references/` & `templates/` di-symlink ke folder ini.
2. Data puller: `python3 panel/data_btc.py` → `panel/last_btc.json` + cetak JSON ke stdout.
3. Panel refresh otomatis:
   ```
   pm2 start "/root/TRADE/analisa bitcoin/panel/jalan.sh" --name btc-panel
   pm2 save
   ```
   Log: `pm2 logs btc-panel`.
4. Cron laporan (opsional, lewat cronjob Hermes): pukul **07:00** dan **16:00 UTC** jalankan prompt:
   ```
   /hermes-btc skor 6 lapis BTC, jalankan penjaga bias, keluarkan template output paten,
   tandai invalidasi dan trigger pemecah range
   ```
5. Alarm panggil ulang dipasang dengan membandingkan `panel/last_btc.json` antar refresh:
   close 4H menembus invalidasi · funding delta > ±0,03% · OI delta > 5% dalam 4 jam.

## Prompt pemicu harian
```
/hermes-btc skor 6 lapis BTC, jalankan penjaga bias, keluarkan template output paten,
tandai invalidasi dan trigger pemecah range
```

## Aturan fallback
- Data lapis tidak tersedia → skor 0, keyakinan −10, tulis "data tidak tersedia".
- Data > 24 jam → keyakinan −10.
- Bila komposit netral → label **NETRAL**, tanpa paksaan arah.
