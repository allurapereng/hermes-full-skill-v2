# Resep Playwright untuk checkout bergerbang

Semua temuan di sini lahir dari kegagalan nyata; urutan langkahnya yang membuat berhasil.

## 1. Bersihkan pengganggu sebelum klik

```python
pg.evaluate("() => document.querySelectorAll('iframe[id*=attentive]').forEach(e=>e.remove())")
pg.evaluate("""() => document.querySelectorAll("iframe[title*='Sign Up']").forEach(e=>e.remove())""")
```

Jangan andalkan `pg.click` biasa: iframe iklan `attn.tv` membuat retry 30 s lalu TimeoutError.

## 2. Modal promo dipicu oleh klik Add, bukan oleh waktu

Polling sebelum Add bisa 240 s tanpa hasil. Urutan yang benar: klik Add dulu, baru tunggu modal, isi, lanjut.

```python
pg.evaluate("() => [...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='Add').pop()?.click())")
for _ in range(20):
    if pg.locator("input[placeholder*='Email Address']").count(): break
    time.sleep(1.5)
if pg.locator("input[placeholder*='Email Address']").count():
    pg.fill("input[placeholder*='Email Address']", email)
    pg.evaluate("() => [...document.querySelectorAll('button')].find(b=>/continue/i.test(b.innerText))?.click()")
    for _ in range(15):
        if not pg.locator("input[placeholder*='Email Address']").count(): break
        time.sleep(1)
```

## 3. Nominal dalam sen + event React

```python
ins = [e for e in pg.query_selector_all("input") if e.is_visible()]
ins[0].click()
pg.keyboard.press("Control+A")
pg.keyboard.type("1000", delay=100)   # $10.00
pg.keyboard.press("Tab")
```

`fill("10")` menghasilkan 0.10 dan tombol Continue tetap disabled.

## 4. Tunggu tombol benar-benar aktif

```python
b = pg.locator("button", has_text="Continue").last
b.scroll_into_view_if_needed()
for _ in range(15):
    if b.is_enabled(): break
    time.sleep(1)
b.click(force=True)
```

## 5. Kartu Stripe

- Form ada di frame ber-URL `js.stripe.com/v3/controller-with-preconnect…`; frame induk selalu 0 input.
- Frame itu berisi 9 input dan baru ter-mount setelah tombol Add diklik.
- Isi berurutan: nomor, expiry `MM/YY`, CVC, ZIP; lalu tombol Save.
- Ada `hcaptcha-invisible` di halaman — jangan menyimpulkan form mati hanya karena klik pertama tidak bereaksi.

## 6. hCaptcha: checkbox lalu tantangan gambar

Jangan pakai satu selektor untuk semua frame: cari frame hCaptcha TERDALAM yang benar-benar punya elemennya, lalu klik dengan mouse memakai rect elemen + origin frame (klik JS saja sering hanya memicu tantangan).

```python
hf = next((f for f in pg.frames if 'hcaptcha' in f.url and
           f.evaluate("() => !!document.querySelector('#checkbox,[role=checkbox],label')")), None)
r = hf.evaluate("() => { const e=document.querySelector('#checkbox,[role=checkbox],label'); const q=e.getBoundingClientRect(); return [q.x,q.y,q.width,q.height]; }")
bb = hf.frame_element().bounding_box()
pg.mouse.click(bb['x']+r[0]+r[2]/2, bb['y']+r[1]+r[3]/2)
```

Tantangan gambar: deteksi `Click ` + `[role=button] > 2`, simpan crop `frame_element().bounding_box()`, lalu klik tile:

```python
rects = cf.evaluate("() => [...document.querySelectorAll('[role=button]')].map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})")
for idx in pilihan:
    if idx >= len(rects): continue                       # grid ronde baru bisa lebih kecil
    sudah = cf.evaluate("(i)=>{const e=document.querySelectorAll('[role=button]')[i];return e&&(e.getAttribute('aria-checked')==='true'||e.getAttribute('aria-pressed')==='true')}", idx)
    if sudah: continue                                   # klik ulang = membatalkan pilihan
    pg.mouse.click(bb['x']+rects[idx][0]+rects[idx][2]/2, bb['y']+rects[idx][1]+rects[idx][3]/2)
```

Setelah 3 ronde gagal, park temuan dan lanjut situs lain.

## 7. Jebakan proses

- `user_data_dir` terkunci selama proses lama hidup (`ProcessSingleton`); tunggu proses keluar.
- `ps | grep '[x].py'` di dalam perintah yang memuat string itu selalu cocok dengan shell sendiri; pakai PID eksplisit atau loop di proses terpisah.
