# Kontrol & tampilan panel — CSS dan verifikasi visual

Dipakai saat operator meminta panel "lebih modern", "rapikan tata letak", atau saat tombol tampak polos/ambigu.

## 1. Tombol dasar (taruh di `<style>` kepala, sekali)

```css
.btn{
  --btn-bg:#fff;--btn-fg:#0f172a;--btn-bd:#e4e7ee;
  appearance:none;border:1px solid var(--btn-bd);background:var(--btn-bg);color:var(--btn-fg);
  padding:9px 16px;border-radius:12px;font-size:12.8px;font-weight:600;font-family:inherit;
  cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap;
  box-shadow:0 1px 2px rgba(15,23,42,.06);
  transition:transform .12s ease,box-shadow .18s ease,border-color .18s ease;
}
.btn:hover{transform:translateY(-1px);box-shadow:0 8px 20px -12px rgba(15,23,42,.45);border-color:#d3d8e3}
.btn:active{transform:translateY(0) scale(.985);box-shadow:inset 0 1px 2px rgba(15,23,42,.14)}
.btn:focus-visible{outline:none;box-shadow:0 0 0 3px rgba(37,99,235,.25)}
.btn.primary{background:linear-gradient(180deg,#1f2b3d,#0f172a);color:#fff;border-color:#0f172a}
.btn.danger{background:#fff;color:#b91c1c;border-color:#fecaca}
```

Jangan menaruh `transition` pada `background`/`color` — lihat bagian 3.

## 2. Segmented control

```css
.seg{display:inline-flex;gap:4px;padding:4px;border-radius:14px;background:#f3f5f9;border:1px solid var(--line);flex-wrap:wrap}
.seg .btn{border:none;background:transparent;box-shadow:none;padding:7px 13px;border-radius:10px;color:#5b6472}
.seg .btn.primary{background:#fff;color:#0f172a;box-shadow:0 1px 2px rgba(15,23,42,.16),0 8px 18px -12px rgba(15,23,42,.55)}
```

Markup: `<div class="seg"><button class="btn" data-x="1">A</button><button class="btn" data-x="2">B</button></div>`.
Penanda aktif di JS (satu helper untuk semua grup):

```js
function markSeg(btns, isActive, accent){
  btns.forEach(b => {
    const on = isActive(b);
    const acc = typeof accent === "function" ? accent(b) : (accent || "#0f172a");
    b.classList.toggle("primary", on);
    b.style.setProperty("background-color", on ? "#ffffff" : "transparent", "important");
    b.style.setProperty("background-image", "none", "important");
    b.style.setProperty("color", on ? acc : "#5b6472", "important");
    b.style.setProperty("box-shadow", on
      ? "0 1px 2px rgba(15,23,42,.16), 0 8px 18px -12px rgba(15,23,42,.55)" : "none", "important");
    b.style.setProperty("opacity", on ? "1" : ".8", "important");
    b.style.setProperty("transition", "none", "important");
  });
}
// pemakaian: markSeg([...document.querySelectorAll('.tfact')], b => b.dataset.tf === AKTIF, '#1d4ed8');
// mode: aksen per tombol → markSeg(btns, aktif, b => b.id === 'btn-live' ? '#b45309' : '#15803d')
```

## 3. Kenapa `!important` + `transition:none`

Di halaman yang tidak pernah repaint (headless, screenshot-only, tab background), transisi CSS pada `background`
dapat membuat `getComputedStyle(el).backgroundColor` **tetap nilai awal** walau elemen sudah punya class `primary`
dan aturan stylesheet `!important`. Gejalanya: tombol tampak aktif tapi terukur transparan, dan engkau memburu
masalah cascade yang tidak ada. Matikan transisi untuk properti state saat menandai, lalu ukur lagi.

Urutan verifikasi yang terbukti:
1. `getComputedStyle(el).backgroundColor` harus `rgb(255, 255, 255)` pada tombol aktif.
2. `el.getAttribute('style')` memuat `!important` untuk properti state (bukti penandaan jalan).
3. `document.documentElement.scrollWidth <= window.innerWidth + 2` (tidak ada overflow horizontal).
4. `screenshot` + `vision_analyze` → tanya cacat konkret: teks terpotong, kartu flat, tombol ambigu.

## 4. Kartu metrik & tabel

```css
.botgrid{background:#fbfcff;border:1px solid var(--line);border-radius:16px;padding:16px 18px}
.botgrid > div span{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.botgrid > div b{font-size:17px;letter-spacing:-.01em}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:4px}
.tablewrap table{min-width:660px}
#kartu dl dd{min-width:0;overflow-wrap:anywhere;word-break:break-word;line-height:1.45}
```

Kelompokkan metrik dalam satu `.botgrid` ber-border — jangan biarkan angka menempel di latar kartu.

## 5. Nav anchor

```css
.nav{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}
.nav a{font-size:12px;font-weight:600;color:#5b6472;text-decoration:none;padding:7px 12px;
  border-radius:999px;border:1px solid var(--line);background:#fff}
.nav a:hover{color:#0f172a;background:#f8fafc;transform:translateY(-1px)}
```

## 6. Checklist sebelum melapor "sudah dirapikan"

- [ ] `<style>` kepala memuat `.btn` (bukan style yatim di section).
- [ ] Semua grup pilihan memakai `.seg` dan punya penanda aktif.
- [ ] Tabel dibungkus `.tablewrap`, tidak ada overflow horizontal.
- [ ] Teks panjang dalam `dl`/sel di-`wrap`, daftar dipotong (2 entri terakhir).
- [ ] `node --check` pada `<script>` yang diekstrak: OK.
- [ ] Id yang dipakai JS == id di HTML (selisih 0).
- [ ] Browser: baris tabel > 0, `jsErrors` kosong, computed style tombol aktif putih.
- [ ] Screenshot + vision: tidak ada teks terpotong / kartu flat.
