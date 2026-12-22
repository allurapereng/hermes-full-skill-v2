---
name: safe-delete-confirmation
description: "Use when confirming destructive actions with a modal."
version: 3.1.0
author: Hermes Agent
license: private
category: ui
tags:
  - ux
  - modal
  - destructive-action
  - confirmation
  - soft-delete
  - accessibility
triggers:
  - "hapus akun dengan konfirmasi"
  - "modal konfirmasi destruktif"
  - "nonaktifkan akun soft-delete"
  - "confirm dialog berbahaya"
dependencies: []
metadata:
  hermes:
    tags:
      - ux
      - modal
      - destructive-action
      - confirmation
      - soft-delete
      - accessibility
    related_skills:
      - nuxaris-bot-development
      - defi-swap-bot-upgrade
---

# Safe Delete Confirmation Pattern

## Overview

When implementing account deletion or other destructive operations in web dashboards, require explicit confirmation rather than a bare click — BUT keep it friction-light. **Long typing confirmation was explicitly rejected by the user** ("gue ngetik panjang terus hilang, udah diganti aja yang mudah"). Approved pattern: clear modal + short keyword (e.g. `CONFIRM`), never a long typed phrase.

## ⚠️ DECIDE THE SEMANTICS FIRST: soft-delete vs hard-delete

Before building the modal, CONFIRM what "delete" means. Case study (Nuxaris bot, Aug 2026):
the agent implemented hard delete (account + wallet + session removed from disk) and the user
tested it, then got alarmed: "account yang didelete itu harusnya gak hilang kan? Masuk karantina
stop apa gimana??" Final approved design was **soft-delete**: mark the record `inactive:true`,
hide it from the UI, keep the data + wallet on disk, and allow re-import of the same email to
reactivate with the SAME wallet. The modal copy MUST match the chosen semantics:

- Hard delete → "DATA AKAN TERHAPUS SELAMANYA!" (red warning)
- Soft delete → "Akun akan DINONAKTIFKAN (berhenti swap). Data & wallet TETAP tersimpan." (yellow/cyan info) — do NOT reuse the red "TERHAPUS SELAMANYA" copy for soft delete; it misleads.

Full soft-delete + reactivation implementation: berkas `soft-delete-reactivation-pattern.md` di skill `nuxaris-bot-development` (tersimpan di arsip `/root/restore/hermes/skills/.archive/`).

## Sumber & pedoman

- GitLab Pajamas (destructive actions): semakin tinggi severity (tak bisa di-undo / data hilang
  permanen), semakin besar friction. High severity → modal konfirmasi atau jalur alternatif; tombol
  konfirmasi memakai varian **danger**, dan pengguna dibantu memahami akibatnya.
- Primer (ConfirmationDialog): dipakai untuk aksi serius/permanen/luas (hapus file, repo, akun;
- aksi tak bisa di-undo; berdampak banyak pengguna). Jangan untuk aksi rutin yang mudah di-undo.
- Phoenix Studio (account deletion, 2026): buat dapat ditemukan, jujur tentang apa yang dihancurkan,
  biarkan pengguna mengambil datanya lebih dulu, lalu benar-benar hapus. GDPR Pasal 17 memberi hak
  erasure; "deactivate diam-diam" alih-alih hapus adalah kegagalan yang khas. Ini sejalan dengan
  keputusan soft-delete di atas: pilih semantik, lalu tulis copy yang jujur.
- Aksesibilitas: fokus awal pada modal, tombol batal bisa dijangkau keyboard, dan jangan
  auto-focus tombol destruktif (Primer pernah mencatat `confirmButtonType danger` auto-focus).

## Core Pattern (approved — modal + short keyword)

### HTML Structure (soft-delete variant — preferred default)
```html
<button class="btn-delete" onclick="showDeleteModal('username')">🗑 Nonaktifkan</button>
<div id="deleteModal" class="modal-overlay">
  <div class="modal-content">
    <h3>🚨 Nonaktifkan Akun?</h3>
    <p class="info">ℹ️ Akun akan DINONAKTIFKAN (berhenti swap).</p>
    <p class="info">✅ Data akun &amp; wallet TETAP tersimpan. Import ulang email yang sama = reaktivasi dengan wallet yang SAMA.</p>
    <button class="btn-cancel" onclick="hideDeleteModal()">BATAL</button>
    <button class="btn-delete-confirm" onclick="executeDelete()">NONAKTIFKAN</button>
  </div>
</div>
```

### HTML Structure (hard-delete variant — ONLY when data truly is destroyed)
```html
<button class="btn-delete" onclick="showDeleteModal('username')">🗑 Delete</button>
<div id="deleteModal" class="modal-overlay">
  <div class="modal-content">
    <h3>🗑 Hapus Akun <span id="delUser">username</span></h3>
    <p class="warning">⚠️ DATA AKAN TERHAPUS SELAMANYA!</p>
    <button class="btn-cancel" onclick="hideDeleteModal()">BATAL</button>
    <button class="btn-delete-confirm" onclick="executeDelete()">DELETE</button>
  </div>
</div>
```

### JavaScript Logic
- Modal shows on click; displays account username + clear warning
- Two distinct color-coded buttons: BATAL (gray) vs DELETE (red) — prevents pause/delete mis-clicks
- API call sends a short keyword (`CONFIRM`), not a long typed sentence
- Auto-close modal on success/failure

### CSS Styling
- Red danger button + gray cancel button (color-coded)
- Modal overlay with blur effect
- Hover effects for visual feedback

## Security Benefits

✅ Prevents accidental clicks (pause vs delete confusion)  
✅ Clear visual feedback + warning text  
✅ Audit trail via server logs  
✅ Low friction for the user  

## Implementation Checklist

- [ ] Semantics decided first: soft-delete (nonaktifkan) vs hard-delete (permanen) — confirm with user
- [ ] Modal copy MATCHES semantics (soft: "TETAP tersimpan"; hard: "TERHAPUS SELAMANYA!")
- [ ] Modal shows account name
- [ ] Two color-coded buttons (BATAL gray / confirm color)
- [ ] API verifies short confirm keyword
- [ ] Success/failure feedback to user
- [ ] Page reload or redirect after successful action
- [ ] For soft-delete: data + wallet preserved on disk, hidden from UI, re-import reactivates

## When to Use

✅ Account deletion  
✅ Configuration wipe/reset  
✅ Critical permission removal  
✅ Data export with permanent deletion  

❌ Low-risk operations (logout, toggle settings)

- Bukan untuk: aksi berisiko rendah yang mudah di-undo (logout, toggle setting); juga bukan dialog konfirmasi untuk alur pembayaran.

## History note

Earlier version of this skill recommended typing the full phrase (`delete akun <username>`); user rejected it — keep confirmation short and visual.

## References

- See session case study: Nuxaris bot dashboard delete implementation (Aug 15, 2026)
- Related skill: `defi-swap-bot-upgrade` — Dashboard enhancement patterns

## Sumber

- `https://design.gitlab.com/patterns/destructive-actions/` — severity menentukan friction; high severity → modal + danger button + jelaskan akibat (dibuka 2026-12-21).
- `https://primer-docs-preview.github.com/product/components/confirmation-dialog/guidelines/` — ConfirmationDialog untuk aksi destruktif/ireversibel/berdampak luas, bukan aksi rutin (dibuka 2026-12-21).
- `https://phoenix.studio/blog/account-deletion-ux-2026` — deletion harus findable, jujur, ekspor data dulu, benar-benar hapus; GDPR Art 17 (dibuka 2026-12-21).

## Verifikasi

- Modal menampilkan nama akun dan copy yang cocok dengan semantik (soft: data TETAP tersimpan; hard: TERHAPUS SELAMANYA).
- Kontrol negatif: aksi soft-delete tidak boleh memakai copy merah `TERHAPUS SELAMANYA`; tombol destruktif tidak boleh auto-focus.
- Uji keyboard: Tab mencapai BATAL dan tombol konfirmasi; Esc menutup modal tanpa mengeksekusi; API menolak tanpa keyword `CONFIRM`.
