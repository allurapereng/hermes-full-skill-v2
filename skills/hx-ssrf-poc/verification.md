# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Lab: OWASP Juice Shop di docker (`lab-juice`, port 3999), listener `python3 -m http.server 8899 --bind 0.0.0.0`.
- BUKTI UTAMA — log listener: `"GET /ssrfA HTTP/1.1" 404` mendarat dari container (IP ter-NAT 50.6.21.132).
- Kontrol negatif: `?url=abc` → target membalas 200 **tanpa** baris log (persis aturan "200 tanpa log = bukan SSRF").
- Jebakan terbukti nyata: listener yang bind `127.0.0.1` saja TIDAK dijangkau container; harus `0.0.0.0` (atau `host.docker.internal`).
- Token budget: SKILL.md 4,0 KB + 2 rujukan + dorks.
