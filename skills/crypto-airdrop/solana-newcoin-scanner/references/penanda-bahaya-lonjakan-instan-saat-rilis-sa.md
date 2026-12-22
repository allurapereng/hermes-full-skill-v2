## Penanda BAHAYA = lonjakan instan saat rilis (satu-satunya kriteria)

Aturan final yang dipakai user: **mcap menembus $70.000 dalam hitungan detik pertama rilis**.
Tidak ada kriteria lain (bukan likuiditas, bukan konsentrasi, bukan tren).

- Waktu rilis: `pairCreatedAt` Dexscreener (untuk pump.fun = waktu token dibuat) → `t_rilis = now - umur_pool`.
- Waktu tembus: snapshot pertama (riwayat + `hidup`) yang `mcap >= 70000`; `detik = t_snapshot - t_rilis`.
- `DETIK_INSTAN = 60` karena snapshot kita berjarak 13–40 dtk — 10 dtk murni tidak terukur tanpa data
  tick. Tampilkan **detik aktual** di alasan supaya user tahu angkanya, jangan klaim “10 dtk”.
- `AMBANG_INSTAN = 70000`.
- Jangan biarkan skor BAHAYA dibanjiri aturan lain: versi pertama (likuiditas, top-10, candle crash) menandai
  270/380 koin → tidak berguna. Satu kriteria = sinyal tetap tajam.

