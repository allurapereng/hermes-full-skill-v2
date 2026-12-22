# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Eksekusi NYATA (pasif, DNS saja) pada domain sendiri:
  `api.data-bot.my.id` → ADA tanpa CNAME (A langsung), `www.data-bot.my.id` → CNAME `data-bot.my.id.` ADA,
  `x402.data-bot.my.id` → **NXDOMAIN** (kontrol negatif untuk cabang "tak ada host").
  `docs.python.org` → `dualstack.python.map.fastly.net.` ADA dan `blog.mozilla.org` → `fqrf52qqc9rm.wpeproxy.com.` ADA
  = kontrol positif CNAME sehat (tidak boleh ditandai).
- Catatan: takeover utuh butuh domain yang CNAME-nya menunjuk layanan yang dilepas; yang terbukti di sini adalah
  seluruh mekanisme sampai keputusan (CNAME → NXDOMAIN/sehat).
- Token budget: SKILL.md 3,8 KB + 2 rujukan + dorks.
