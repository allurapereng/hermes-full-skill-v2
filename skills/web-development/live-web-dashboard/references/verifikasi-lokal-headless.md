# Verifikasi interaksi panel lewat Chrome headless (playwright)

## Kapan dipakai

- Halaman panel hanya bisa dibuka dari VPS (`bind 127.0.0.1`, atau lewat proksi `/nama/` di panel 8080) dan harness
  browser menolak alamat privat/internal — termasuk saat alamatnya diganti ke IP publik VPS itu sendiri.
- Butuh bukti **interaksi**, bukan hanya penyajian: umpan balik tombol salin, perubahan kategori ambang, jumlah kartu
  yang berubah, tabel yang harus terisi N baris. `curl` + `node --check` tidak bisa membuktikan satu pun dari itu.

`google-chrome` / `google-chrome-stable` ada di VPS dan playwright python terpasang, jadi tidak perlu unduh browser baru.

## Resep

```python
from playwright.sync_api import sync_playwright

TEKS_UJI = "…isi kolom yang memicu tiap cabang…"

with sync_playwright() as pw:
    p = pw.chromium.launch(channel="chrome", args=["--no-sandbox"])   # pakai Chrome sistem
    hal = p.new_page(viewport={"width": 1280, "height": 900})        # viewport di sini, bukan di browser
    galat = []
    hal.on("pageerror", lambda e: galat.append(str(e)))
    hal.on("console", lambda m: galat.append("console:" + m.text) if m.type == "error" else None)

    hal.goto("http://127.0.0.1:8080/<nama>/", wait_until="domcontentloaded")
    hal.wait_for_timeout(1200)
    hal.fill("#masuk", TEKS_UJI)
    hal.evaluate("[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='RAPIKAN').click()")
    hal.wait_for_selector(".blok", timeout=20000)                    # tunggu ELEMEN hasil, bukan sleep panjang
    hal.wait_for_timeout(600)

    print("item:", hal.eval_on_selector_all(".blok", "e=>e.length"))
    print("baris/item:", hal.eval_on_selector_all(".blok pre", "e=>e.map(p=>p.innerText.split('\\n').length)"))
    print("overflow:", hal.evaluate("document.body.scrollWidth - window.innerWidth"))
    print("galat:", galat[:4])
    p.close()
```

Jalankan dua viewport (1280 dan 390) dalam satu skrip, dan ulangi tiap kasus uji (nilai tepat di batas ambang, jumlah
record berbeda, field kosong) sambil mencetak hasil per kasus — satu kasus hijau bukan bukti untuk kasus lain.
Simpan skripnya di scratch (`/root/.hermes/cache/scratch/uji_<panel>_ui.py`) supaya bisa dijalankan ulang setelah
perubahan berikutnya.

## Jebakan yang sudah memakan waktu

- **`browser.set_viewport_size(...)` tidak ada** → `AttributeError: 'Browser' object has no attribute …`. Viewport hanya
  bisa diberikan saat membuat page (`new_page(viewport={...})`).
- **`page.click("text=KATA")` mengenai elemen lain yang memuat kata itu** — judul `<h1>` sering memuat kata yang sama
  dengan tombolnya (mis. "AWS RAPIKAN" vs tombol "RAPIKAN"), jadi klik tidak pernah menyentuh tombol dan halaman tampak
  "tidak bereaksi". Klik lewat `evaluate` dengan pencocokan `innerText.trim() ===` persis.
- **Jangan memakai `wait_for_timeout` panjang sebagai pengganti penantian keadaan.** Pakai `wait_for_selector(<elemen
  hasil>)`; `wait_for_timeout` hanya untuk hal yang memang berbasis waktu (animasi umpan balik tombol ~1,4 dtk). Membaca
  DOM sebelum hasil dirender menghasilkan kesimpulan salah, bukan temuan.
- **`eval_on_selector_all` yang mengindeks elemen tak ada melempar** (`Cannot read properties of undefined`) — cetak
  jumlah elemen (`e=>e.length`) sebelum mengindeks `e[0]`.
- **Galat JS di dalam satu fungsi tidak muncul di layar maupun di `curl`** — kumpulkan `pageerror` + `console.error`.
  Galat 404 aset kecil (favicon) adalah kebisingan yang layak dibersihkan (`<link rel="icon" href="data:,">`).
- **Mobile: ukur, jangan simpulkan.** Set viewport 390, `location.reload(true)` dulu (CSS lama bisa masih ter-cache di
  sesi yang sama), baru hitung `document.body.scrollWidth - window.innerWidth` (harus ≤ 0) dan jumlah kartu yang utuh.
