---
name: weekly-review-planning
description: "Use when running a weekly GTD review and plan."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [gtd, weekly-review, planning, calendar, commitments, triage]
triggers:
  - "jalankan weekly review / reset mingguan"
  - "apa yang saya janjikan dan apa yang tergelincir"
  - "rencanakan minggu depan dari kalender, task, notes"
  - "proyek mandek, waiting item, someday/maybe"
  - "cron tick weekly-review"
dependencies: [akses task/project store, calendar connector, email/notes connector sesuai sistem user]
metadata:
  hermes:
    category: productivity
---

# Weekly Review and Planning

Reset mingguan yang dibatasi waktunya, memakai kerangka Getting Things Done: kumpulkan
komitmen lepas, beri tiap proyek aktif next action, cek Waiting For, kalender, Someday/Maybe,
lalu pilih fokus minggu depan yang **muat di kapasitas nyata**. Ini tugas berulang konkret
(cocok jadi cron), bukan esai metodologi.

Checklist 6 langkah yang dipakai (adaptasi praktis, bukan worksheet resmi David Allen):
1 collect & clarify inbox; 2 review active projects; 3 check Waiting For; 4 review calendar;
5 review Someday/Maybe; 6 choose next week's focus.

## When to use

- "Jalankan weekly review saya." / "Apa yang tergelincir?"
- "Rencanakan minggu depan dari kalender, tasks, dan notes."
- Mencari proyek mandek, item menunggu orang lain, komitmen tanpa next action.
- Cron `weekly-review` berbunyi.

**Bukan untuk:** daily brief (pakai referensi daily-brief di `google-workspace`); triase satu
inbox email (`email/email-inbox-triage`); perencanaan proyek tunggal jangka panjang.

## Langkah kerja

1. **Set sistem & jendela.** Konfirmasi timezone, periode review, horizon rencana, task
   store otoritatif, kalender, inbox, dan izin tulis. Default: rekomendasi/draf, bukan mutasi.
   Selesai bila konflik source-of-truth punya pemenang yang dinyatakan.
2. **Kalender, retrospektif lalu horizon.** Lihat minggu selesai untuk rapat/komitmen, lalu
   1-2 minggu ke depan untuk tenggat, perjalanan, persiapan, kapasitas. Tangkap follow-up
   dari event lampau dan bentrok yang akan datang.
3. **Bersihkan inbox capture.** Task inbox, notes (`obsidian`/Notion), email berflag
   (`email-inbox-triage` memiliki triase thread). Tiap item → next action, project, waiting,
   scheduled, someday, reference, archive, atau usulan hapus. Hitung sisa yang belum diproses.
4. **Rekonsiliasi proyek aktif.** Per proyek: hasil yang diinginkan, next action, owner,
   tenggat, blocker, aktivitas bermakna terakhir, link sumber. Tandai proyek tanpa next
   action, tanggal terlewat, duplikat, status kontradiktif.
5. **Waiting For.** Cari janji yang dibuat user dan barang yang ditunggu dari orang lain.
   Usulkan follow-up dengan tanggal + kanal. Diam bukan berarti selesai.
6. **Someday/Maybe.** Tiap ide: putuskan keep, activate, atau drop — tulis keputusannya.
7. **Rencana sadar kapasitas.** Hitung beban kalender tetap; pilih sedikit outcome mingguan +
   next action dekat. Urut: konsekuensi, tenggat, dependensi, effort. Jangan isi semua jam
   kosong. Sebut apa yang **ditunda**.
8. **Terapkan yang disetujui.** Update task/proyek, calendar hold, arsipkan item, draf
   follow-up — hanya bila disetujui. Baca balik setiap record yang berubah.

Batas waktu: pasang timer (mis. 60-90 menit). Saat habis, tutup di posisi sekarang dan catat
sisa — jangan lanjut merapikan label.

## Contoh

```markdown
## Overdue / at risk
- Proposal ACME — tenggat Jum, next action belum ada → usul: "kirim draf harga ke Rina, Kam 10:00" (butuh approval)
## Waiting for
- Logs fixture dari Maya — diminta 12 Des, follow-up 18 Des, baru 0 balasan → usul ping Slack #ops
## Minggu depan
- 3 outcome: (1) proposal ACME terkirim, (2) migrasi billing staging, (3) review akses Q1
- Ditunda: riset vendor CRM (kapasitas habis oleh 3 rapat tetap + cuti Kam)
```

## Edge case

- **Proyek mandek → spiral rasa bersalah.** Akui mandek, putuskan sadar: continue, defer,
  atau drop. Jangan membawa semua item belum selesai sebagai prioritas tinggi.
- **Kalender kosong tapi task menumpuk** → rencana tidak realistis; hitung ulang jam kerja
  efektif, kurangi outcome.
- **Dua sistem menyimpan task sama** → pilih satu pemenang, tandai yang lain read-only.
- **Inbox >200 item** → jangan diproses semua; tandai batch teratas, laporkan sisa.
- **Item waiting tanpa tanggal** → beri tanggal follow-up, kalau tidak akan hilang.
- **Zona waktu beda** → konversi ke timezone user sebelum menyebut "besok".

## Guardrail (batas tulis)

- Default: usulan, bukan mutasi. Mutasi hanya untuk scope yang disetujui user.
- Jangan menghapus/menjadwalkan ulang komitmen pribadi tanpa persetujuan.
- Jangan menyimpulkan "selesai" dari diamnya orang lain.
- Semua perubahan dibaca balik dari provider sebelum dilaporkan.

## Kriteria selesai

- [ ] Minggu selesai **dan** horizon rencana tercakup, atau gap disebut.
- [ ] Setiap flag mandek/waiting tertaut ke record, event, atau thread spesifik.
- [ ] Tidak ada mutasi tanpa persetujuan; yang disetujui sudah diverifikasi.
- [ ] Rencana menyebut yang ditunda, bukan hanya yang dipilih.

## Bentuk output

1 Menang & komitmen selesai · 2 Terlambat/berisiko · 3 Waiting/follow-up · 4 Proyek mandek ·
5 Outcome minggu depan + kendala kalender · 6 Usulan update menunggu approval · 7 Gap cakupan.

## Sumber

- https://super-productivity.com/blog/gtd-weekly-review-guide/
- https://en.wikipedia.org/wiki/Getting_Things_Done
