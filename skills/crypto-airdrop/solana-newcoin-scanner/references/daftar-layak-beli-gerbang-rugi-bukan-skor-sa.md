## Daftar LAYAK BELI: gerbang rugi, bukan skor saja

Skor ML/audit saja tidak cukup; daftar beli memakai gate keras + tier. Kolom `koin.pilih`
(1=LAYAK, 2=PANTAU, 0=tidak) diisi `pilih.py`; detail gate dan alasan penolakan di
`references/layak-beli-gerbang-rugi.md`. Jangan pernah menampilkan koin tanpa gate ini sebagai
"layak beli" — data holder 0 / liq tipis adalah penyebab utama rugi.

`/analisa` dibatasi koin rilis **≤ 4 jam** dan mcap **≥ $5.000**; sumber riwayat yang basi (>1 jam)
wajib dilewati agar koin baru tidak terbuang. Filter, sumber, dan sambungan UI: lihat
`references/panel-analisa-analisa-root-analisa-port-8112.md`.

