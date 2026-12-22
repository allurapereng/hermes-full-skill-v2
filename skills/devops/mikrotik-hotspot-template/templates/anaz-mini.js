/* anaz-mini.js — pengganti jquery.js + bootstrap.js + modal.js untuk template hotspot MikroTik.
   Fungsi Bootstrap 3 yang dipertahankan: collapse (menu navbar + accordion FAQ), modal (+ backdrop),
   carousel, tooltip/popover. Tanpa pustaka apa pun supaya halaman ringan & cepat. ~6 KB.
   Pasang: salin ke js/anaz-mini.js lalu panggil <script src="js/anaz-mini.js"></script> sebelum </body>.
   Markup HTML TIDAK perlu diubah (tetap pakai data-toggle/data-target/data-dismiss/data-ride). */
(function () {
  "use strict";

  function $(s, akar) { return (akar || document).querySelector(s); }
  function $$(s, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(s)); }

  /* ------------------------------------------------------------- collapse */
  function toggleCollapse(tombol) {
    var sel = tombol.getAttribute("data-target") || tombol.getAttribute("href");
    if (!sel || sel.charAt(0) !== "#") return;
    var panel = $(sel);
    if (!panel) return;
    var terbuka = panel.classList.contains("in");
    var induk = tombol.getAttribute("data-parent");
    if (induk && !terbuka) {
      $$(induk + " .collapse.in").forEach(function (lain) {
        if (lain !== panel) lain.classList.remove("in");
      });
    }
    panel.classList.toggle("in", !terbuka);
    panel.style.height = "";
    tombol.setAttribute("aria-expanded", String(!terbuka));
    tombol.classList.toggle("collapsed", terbuka);
  }

  /* ---------------------------------------------------------------- modal */
  function bukaModal(id) {
    var m = $(id);
    if (!m) return;
    var back = document.createElement("div");
    back.className = "modal-backdrop fade in";
    document.body.appendChild(back);
    m.style.display = "block";
    m.classList.add("in");
    document.body.classList.add("modal-open");
    document.body.style.overflow = "hidden";
  }
  function tutupModal(m) {
    m = m || $(".modal.in");
    if (!m) return;
    m.classList.remove("in");
    m.style.display = "none";
    var b = $(".modal-backdrop");
    if (b) b.parentNode.removeChild(b);
    document.body.classList.remove("modal-open");
    document.body.style.overflow = "";
  }

  /* ------------------------------------------------------------- carousel */
  function carousel(el) {
    var slides = $$(".item", el);
    if (slides.length < 2) return;
    var titik = $$(".carousel-indicators li", el);
    var kini = Math.max(0, slides.findIndex(function (s) { return s.classList.contains("active"); }));
    function tampil(i) {
      i = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle("active", k === i); });
      titik.forEach(function (t, k) { t.classList.toggle("active", k === i); });
      kini = i;
    }
    var jalan = null;
    function otomatis() {
      var jeda = parseInt(el.getAttribute("data-interval"), 10) || 4000;
      if (jalan) clearInterval(jalan);
      jalan = setInterval(function () { tampil(kini + 1); }, jeda);
    }
    el.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-slide],[data-slide-to]") : null;
      if (!t) return;
      e.preventDefault();
      if (t.hasAttribute("data-slide-to")) tampil(parseInt(t.getAttribute("data-slide-to"), 10) || 0);
      else tampil(kini + (t.getAttribute("data-slide") === "prev" ? -1 : 1));
      otomatis();
    });
    tampil(kini);
    if (el.getAttribute("data-ride") === "carousel" || el.getAttribute("data-interval")) otomatis();
  }

  /* ------------------------------------------------------ tooltip/popover */
  function kunci(el) {
    var isi = el.getAttribute("data-content") || el.getAttribute("title") || "";
    if (!isi) return;
    var k = document.createElement("div");
    k.className = "anaz-keterangan" + (el.getAttribute("data-toggle") === "popover" ? " popover" : "");
    k.textContent = isi;
    el.parentNode.insertBefore(k, el);
    el.setAttribute("data-ket", "1");
    setTimeout(function () { k.classList.add("tampil"); }, 10);
    el.__ket = k;
  }
  function lepas(el) {
    if (el.__ket && el.__ket.parentNode) el.__ket.parentNode.removeChild(el.__ket);
    el.__ket = null;
  }

  /* -------------------------------------------------------------- pemasang */
  document.addEventListener("click", function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    var tutup = t.closest('[data-dismiss="modal"]');
    if (tutup) { e.preventDefault(); tutupModal(tutup.closest(".modal") || t.closest(".modal")); return; }

    if (t.classList.contains("modal") && t.style.display === "block") { tutupModal(t); return; }

    var m = t.closest('[data-toggle="modal"]');
    if (m) {
      e.preventDefault();
      bukaModal(m.getAttribute("data-target") || m.getAttribute("href"));
      return;
    }

    var c = t.closest('[data-toggle="collapse"]');
    if (c) { e.preventDefault(); toggleCollapse(c); return; }

    var kt = t.closest('[data-toggle="tooltip"],[data-toggle="popover"]');
    if (kt) {
      if (kt.getAttribute("data-ket")) lepas(kt); else kunci(kt);
      return;
    }
    $$(".anaz-keterangan").forEach(function (k) { k.parentNode.removeChild(k); });
    $$("[data-ket]").forEach(function (x) { x.removeAttribute("data-ket"); x.__ket = null; });
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") tutupModal();
  });

  function siap() {
    $$('[data-ride="carousel"]').forEach(carousel);
    /* menu navbar: tutup otomatis setelah memilih tujuan di HP */
    $$(".navbar-collapse a").forEach(function (a) {
      a.addEventListener("click", function () {
        var p = a.closest(".navbar-collapse");
        if (p && window.innerWidth < 768) p.classList.remove("in");
      });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", siap);
  else siap();
})();
