# Dorks — menemukan titik SSTI

Mesin: Google/Bing, GitHub code search, Shodan, Nuclei `-tags ssti`.

- `inurl:"?tpl="` / `inurl:"?template="` / `inurl:"?view="`
- `inurl:"?name=" intext:"Hello {{"` — greeting personal
- `intext:"{{7*7}}"` — halaman yang sengaja menampilkan contoh
- `"Powered by Twig"` / `"Twig Version"` / `"Jinja2"` di footer error
- `intitle:"invoice" inurl:preview` — preview PDF/invoice dari template
- `inurl:email-template` / `inurl:newsletter/preview`
- `"Smarty" "Fatal error" intext:"tpl"` — Smarty bocor di pesan error
- `inurl:"/render?tpl="` / `inurl:"/preview?body="`
- Shodan: `http.html:"{{" http.title:"preview"`
- GitHub: `path:*.twig "{{ app.request"`, `language:php "->render(" $_GET`

## Penanda cepat di respons
- `{{7*7}}` → `49` = evaluasi server.
- `{{7*'7'}}` → `7777777` Jinja2, `49` Twig/PHP, error Freemarker/Smarty.
- `{{_self}}` → objek `Twig\Template` = Twig.
- `{{7*7}}` tetap mentah + JS hidup → curigai client-side, bukan lane ini.
