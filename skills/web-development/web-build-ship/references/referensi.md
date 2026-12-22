## Referensi

- `scripts/shot_halaman.py` — jepret + verifikasi halaman (luber, canvas, galat konsol)
  lewat Playwright + Chrome sistem; dipakai untuk bukti rilis dan untuk halaman ber-animasi.
- `scripts/ukur_hal.py` — ukur TTFB/FCP/LCP/permintaan/byte satu URL lewat Playwright + Chrome sistem
  (dipakai untuk membuktikan perbaikan performa, bukan mengklaim).
- `scripts/cek_visual_ketat.py` — satu perintah untuk gerbang rupa: galat konsol, luber dokumen,
  teks terpotong per-elemen, kontras < 4,5:1, dan LCP, di 1440 px dan 390 px sekaligus.
- `references/page-gates.md` — cara mengukur kontras/CLS/LCP, angka lapangan per
  halaman, dan ambang yang dipakai.
- `references/rupa-publik-agentik.md` — spesifikasi rupa halaman publik yang disetujui operator
  (tema robotik gelap, palet, hero, JSON-LD, anggaran byte) + cara menyerahkan bukti.
- `references/deploy-paths.md` — perintah persis tiap jalur deploy, header cache,
  dan quirk MCP/Cloudflare.
- `web-visual-elite` — kalau yang diminta "lebih bagus dari contoh".
- `publish-site` — deploy berversi (Pages/GitHub/Netlify) dengan riwayat.
- `live-web-dashboard` — panel yang menarik data berkala (CLS tinggi wajar).

