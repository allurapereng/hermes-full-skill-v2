---
name: eu-web-compliance
description: 'Use when auditing EU cookie consent and accessibility.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Eu web compliance

## When to use

- Review cookie consent, tracking script, dan tag manager terhadap GDPR, ePrivacy, dan pola CNIL.
- Cek pola aksesibilitas untuk European Accessibility Act (EAA 2025) dan WCAG 2.1 AA (landmark, focus order, accessible name, contrast).
- Butuh footer legal Prancis/EU (Mentions légales LCEN, Politique de confidentialité, Déclaration d'accessibilité, CGV/DSA).

- Bukan untuk: nasihat hukum mengikat, audit cookie runtime di browser, atau sertifikasi conformance WCAG penuh.

## Alur kerja

1. Scan target lokal: `node skills/eu-web-compliance/scripts/audit-compliance.mjs <target-dir>`.
2. Baca temuan: markup/script mencurigakan, font CDN, preconnect, checkbox, dsb.
3. Periksa source: script, pixel, embed, atau thumbnail tidak boleh fetch sebelum grant yang relevan; placeholder inert tanpa URL jaringan.
4. Ganti Google Fonts CDN dengan file lokal; hapus vendor preconnect.
5. Perbaiki consent UI: tolak dan terima sama menonjol di layer pertama; jangan preselect, scroll-accept, atau menyembunyikan "Reject all".
6. Perbaiki aksesibilitas: native `button` untuk aksi, `a` untuk navigasi, focus outline terlihat, landmark lengkap.
7. Tambah footer legal (contoh di bawah); jangan mengarang identitas, klaim conformance, atau angka.
8. Verifikasi ulang dengan scan dan membaca diff. Ingat: scan ini heuristik statis, bukan bukti conformance runtime.

## Perintah kunci

```
node skills/eu-web-compliance/scripts/audit-compliance.mjs <target-dir>
```

```html
<footer lang="fr">
  <nav aria-label="Informations légales">
    <a href="/mentions-legales">Mentions légales</a>
    <a href="/confidentialite">Politique de confidentialité</a>
    <a href="/accessibilite">Déclaration d’accessibilité</a>
    <a href="/conditions-generales-de-vente">Conditions générales de vente</a>
  </nav>
</footer>
```

## Jebakan

- Script hanya heuristik statis: tidak membuktikan consent gating runtime, perilaku tag manager, atau conformance EAA/WCAG penuh.
- Zero-dependency, read-only, tanpa request jaringan dan tanpa tulis filesystem.
- `role="button"` pada div/span tidak memberi perilaku keyboard; pakai elemen native.
- Menghapus focus outline tanpa pengganti melanggar aksesibilitas.
- Jangan mengklaim "GDPR compliant" atau "WCAG AA certified" dari hasil scan.

## Verifikasi

- Jalankan `audit-compliance.mjs` pada satu contoh, cek exit code 0 dan laporan nyata.
- Jalankan 2x; jumlah temuan harus stabil.
- Uji halaman dengan script tracker: harus terdeteksi; halaman bersih harus lolos.
- Cocokkan temuan dengan source sebelum melaporkan.

## Sumber

- https://www.cnil.fr/en/cookies
- https://eur-lex.europa.eu/eli/dir/2019/882/oj
- https://www.w3.org/WAI/WCAG21/quickref/
- https://commission.europa.eu/law/law-topic/data-protection_en
