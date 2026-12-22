# Prosedur

## Prosedur

1. **Ekstrak di scratch** (`$BH_AGENT_WORKSPACE` atau folder kerja), jangan sentuh zip asli operator.
   Inventaris dulu: kelas yang dipakai (`grep -oh 'class="[^"]*"' *.html | tr ' ' '\n' | sort -u`),
   lalu per halaman hitung `carousel` / `modal` / `collapse` / `glyphicon` dan daftar `<script src>` —
   ini yang menentukan fitur mana butuh JS dan mana yang bisa jadi CSS murni.
2. **Petakan penanda MikroTik** tiap halaman: `grep -o '\$(\([a-z0-9-]*\))' <berkas> | sort -u`.
   Semuanya wajib tetap utuh (lihat `references/penanda-mikrotik-per-halaman.md`).
3. **CSS**: mode RINGAN → JANGAN menulis CSS baru; jalankan `scripts/purge_bootstrap_css.py <folder_template>`
   (aturan bootstrap asli dipertahankan apa adanya, hanya dipangkas) lalu opsi `--minify`. Mode MODERN → tulis
   SATU berkas CSS baru (mis. `css/anaz.css`) yang meniru subset Bootstrap yang benar-benar dipakai
   (`container/row/col-*/well/panel/panel-group/table/btn/navbar/modal/carousel/form-control/img-responsive/
   sr-only/sr-only`) dengan desain mobile-first + modern. Ikon font diganti emoji:
   `.glyphicon-shopping-cart:before{content:"🛒"}` dst — hemat ±100 KB dan tetap tajam di semua layar.
4. **Skrip Python untuk menyeragamkan isi HTML** (skrip sadar-tag sendiri, bukan utilitas baris-per-baris): buang `<link>` bootstrap &
   `css/style.css`, buang `<script src>` jquery/bootstrap/modal.js/html5shiv/respond, sisipkan CSS baru +
   `<meta name="theme-color">`, ganti blok `<nav…>…</nav>` dengan navbar CSS-only, ubah
   `<button data-toggle="modal" data-target="#x">` → `<a href="#x">`, buang `data-toggle="collapse"
   data-parent="#accordion"`, dan buang skrip kredit tersamar `document.write(unescape('…'))` yang diselipkan
   pembuat template (ada di hampir semua halaman).
5. **Interaksi tanpa JavaScript** (inilah inti "ringan"): navbar ☰ = `<input type="checkbox" id="__menu">` +
   `<label for="__menu">` + `.menu` yang `display:none` dan `#__menu:checked ~ .menu{display:flex}`;
   modal = `a[href="#id"]` + `.modal{display:none}` `.modal:target{display:flex}`;
   accordion FAQ = `.panel-collapse.collapse{display:none}` `.panel-collapse.collapse:target{display:block}`
   (biarkan `href="#collapseN"` dari markup lama).
6. **Perbaikan tampilan berdampak**: tabel `display:block;overflow-x:auto;white-space:nowrap` di HP dan
   `display:table` di layar lebar; kartu info (ikon + label + angka) menggantikan tombol berikon telanjang;
   tombol ber-`style` inline dikonversi jadi kelas warna (petakan hex → kelas) supaya seragam dan tetap beragam.
7. **Kompres gambar** dengan PIL sebelum menutup pekerjaan (logo 387 KB → 45 KB; header 77 → 35 KB).
   Buang `Thumbs.db` (sampah Windows, sering ratusan KB).
8. **Buang berkas tak terpakai ke folder cadangan** `_asli/` (bootstrap*.css, jquery.js, bootstrap*.js, modal.js,
   npm.js, `fonts/`) — jangan dibiarkan di dalam paket; kalau `lv/` dan `xml/` tidak merujuk CSS lama, biarkan
   apa adanya (dipakai mode WISPr).
9. **Verifikasi sebelum zip** — lihat § Verifikasi.
10. **Zip langsung in-process** dengan modul `zipfile` (rantai `&&`, `nohup`, dan hapus rekursif ditolak penjaga
    host): zip ke `/root/<NAMA>-MOBILE-MODERN.zip`, kecualikan folder contoh-isian `_uji`, sertakan `_asli/` +
    `README-MOBILE.md`, lalu kirim ke chat sebagai MEDIA.

