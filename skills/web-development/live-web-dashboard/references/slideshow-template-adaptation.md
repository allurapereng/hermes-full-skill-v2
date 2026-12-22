# Adaptasi template slideshow → dashboard 1 halaman scroll

Catatan kedalaman buat `live-web-dashboard`. Contoh konkret: template slideshow (kelas TemplateMo Lustro) yang diubah jadi dashboard monitoring.

## Daftar kunci CSS yang harus dibuka

| Kunci di template | Dampak kalau dibiarkan | Override (taruh style blok TERAKHIR) |
|---|---|---|
| `html, body{…overflow:hidden}` | Scroll root mati: wheel + anchor mati | `html{overflow-y:auto!important;overflow-x:hidden!important;height:auto!important}` + idem untuk `body` |
| `@media(max-width:640px){html,body{overflow:hidden}}` | Di HP tetap terkunci | salinan override di dalam media query yang sama, tetap `!important` |
| `.deck{position:fixed;inset:0;overflow:hidden}` / `.slide{position:absolute}` | Konten menumpuk satu layar | hapus markup-nya; `.reveal{opacity:1!important;transform:none!important}` biar tak ada animasi tertunda |
| `body{height:100%}` | Tinggi html mentok 1 layar | `height:auto!important;min-height:100%` |

Urutan cascade menentukan: sisipkan blok override SETELAH style template. Kalau sisipan memakai `replace(anchor, …, 1)`, anchor harus persis cocok — lihat prosedur langkah 3 skill.

## Susunan assembly yang valid

```
head (template styles) + <style>override</style> + </head> + <body>
  + chrome (brand, nav anchor) + <main> sections + <script>data live</script>
+ </body></html>
```

Assert di generator: `html.count('</head>')==1`, `html.lower().count('<body')==1`, `html.count('</body>')==1`.

## Skrip uji browser (browser_exec — kodenya Python, JS di dalam js())

```python
import time
goto_url(url); wait_for_load(); time.sleep(5)
# 1. computed overflow terbuka
print(js("({h:getComputedStyle(document.documentElement).overflowY,b:getComputedStyle(document.body).overflowY})"))
# 2. wheel nyata → scrollTop berubah
cdp("Input.dispatchMouseEvent", type="mouseWheel", x=640, y=400, deltaX=0, deltaY=800, modifiers=0)
time.sleep(1.5); print("wheel ->", js("document.scrollingElement.scrollTop"))
# 3. round-trip nav: pergi + balik home
js("[...document.querySelectorAll('#sectionTag a')].find(x=>x.textContent.includes('Status')).click()")
time.sleep(2); print("Status ->", js("document.scrollingElement.scrollTop"))
js("[...document.querySelectorAll('#sectionTag a')].find(x=>x.textContent.includes('Cover')).click()")
time.sleep(2.5); print("Cover  ->", js("document.scrollingElement.scrollTop"))  # wajib 0
```

Penilaian dari ANGKA scrollTop, bukan kelihatan render. Kalau `window.scrollBy` pun tetap 0 → kunci di CSS (cek computed overflow), bukan event dispatch.

## Assertion copy generator

- String terlarang dicek pada MARKUP hasil akhir; komentar sisa template yang tak berpengaruh dikecualikan (assert elemennya, mis. `class="menu-btn"`, bukan teks komentar).
- Frasa meta-komentar UI ("dipisah biar jelas") masuk daftar terlarang sejak awal supaya tak balik lagi.