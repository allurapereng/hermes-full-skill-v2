---
name: email-issue-fixer
description: 'Use when proofreading a draft email before sending.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [email, proofreading, grammar, links, utm]
triggers: ["fix my email", "proofread email before send", "cek grammar email", "clean tracking links", "email typo"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Email issue fixer — rapikan draf tanpa mengubah suara penulis

Memperbaiki kesalahan kecil yang membuat email terlihat ceroboh (typo, artikel, subjek–predikat,
kapitalisasi, spasi ganda, tautan pelacak) **tanpa** menyentuh suara, janji, atau struktur yang dipilih
penulis. Selalu mengembalikan draf terkoreksi + daftar perubahan.

## When to use

- Pengguna minta "fix my email", "cek grammar sebelum kirim", "proofread this email", atau pembersihan pra-kirim.
- Pengguna minta "clean the links" / hapus parameter pelacak dari URL di email (selalu atas permintaan eksplisit).
- Draf akan dikirim ke penerima eksternal dan salah ketik kecil berisiko reputasi.

- Bukan untuk: menulis ulang nada/panjang/struktur (tulis ulang butuh arahan pengguna dulu); email
  marketing panjang (`content-creator`, `boring-marketing-email-sequences`); mengirim/menjadwalkan email
  (skill ini tidak mengirim); menerjemahkan email.

## Aturan inti

**Pass 1 — koreksi saja.** Perbaiki:
- kata ganda ("a a", "the the") dan artikel salah — pilih a/an dari bunyi: "an hour", "a university",
  "a one-time offer";
- subjek–predikat ("the reports is done" → "the reports are done");
- salah kata: your/you're, its/it's, than/then, affect/effect, their/there;
- kapitalisasi, spasi ganda, tanda baca hilang/ganda.

**Jangan diubah (itu suara, bukan error):** fragmen kalimat, kontraksi, paragraf satu baris, sapaan/tanda
tangan huruf kecil, bahasa informal/slang, repetisi untuk penekanan. Kalau ragu → biarkan dan sebut di ringkasan.

**Pass 2 — tautan (hanya bila diminta).** Buang parameter:
`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `mc_cid`, `mc_eid`, `fbclid`,
`gclid`, `igshid`, `_hsenc`, `_hsmi`. Pertahankan parameter fungsional (`id`, `token`, `lang`).

**Selalu kembali:** draf terkoreksi dalam format/layout asli, daftar "Changes made" satu baris per perubahan,
daftar "Left alone" untuk suara/tautan ambigu. Jika tidak ada yang salah, katakan terus terang — jangan
mengarang perubahan.

**Jangan:** mengirim/menjadwalkan/mengarsipkan email; mengulang kredensial/token/data pribadi dari dalam tautan;
menulis ulang nada/panjang/struktur tanpa diminta.

## Langkah kerja

1. Baca draf utuh; tandai format asli (plain text / HTML, senarai, tanda tangan).
2. Pass 1: tempel perbaikan hanya pada kesalahan pasti; catat tiap perubahan.
3. Pass 2: hanya jika diminta, parse URL (`urllib.parse`), buang parameter pelacak, tampilkan URL bersih.
4. Tulis "Changes made" dan "Left alone"; jangan menyentuh hal yang ditandai left alone.
5. Serahkan draf; pengguna yang menekan kirim.

## Contoh nyata

```
Masuk : Please find attached a a copy of the report. Our sales team achieved a amazing quarter.
Keluar: Please find attached a copy of the report. Our sales team achieved an amazing quarter.
Changes made: "a a" -> "a"; "a amazing" -> "an amazing".
```

```python
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
DROP = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content",
        "mc_cid","mc_eid","fbclid","gclid","igshid","_hsenc","_hsmi"}
def clean(url):
    s = urlsplit(url)
    q = [(k, v) for k, v in parse_qsl(s.query, keep_blank_values=True) if k not in DROP]
    return urlunsplit((s.scheme, s.netloc, s.path, urlencode(q), s.fragment))
print(clean("https://app.example.com/reports?utm_source=newsletter&utm_medium=email&id=123"))
# https://app.example.com/reports?id=123
```

## Jebakan

- **Mengubah gaya** (memendekkan, formalisasi) → melampaui permintaan; tidak boleh.
- **Menghapus parameter fungsional** saat membersihkan tautan (mis. `id`, `token`) → tautan rusak.
- **Mengulang isi token/kredensial** yang ada di URL ke daftar perubahan → bocor; cukup sebut "parameter pelacak dihapus".
- **Menganggap tanda seru/kalimat pendek sebagai error** → itu nada penulis.
- Menandai "Left alone" tanpa menyebut alasannya menyulitkan pengguna memutuskan.
- Email HTML: jangan merusak tag/atribut saat mengganti teks; hitung entitas (`&amp;`) di URL.

## Verifikasi

- Output memuat tiga bagian: draf, Changes made, Left alone (kosong bila tak ada).
- Diff manual: hanya perubahan yang tercantum di "Changes made" yang benar-benar berbeda.
- Uji negatif: draf tanpa kesalahan harus menghasilkan "tidak ada perubahan", bukan edit kosmetik.
- Uji URL: `?utm_source=x&id=123` → `?id=123`; `?id=123` tetap.

## Sumber

- https://github.com/sickn33/antigravity-awesome-skills/blob/main/plugins/agentic-awesome-skills-claude/skills/email-issue-fixer/SKILL.md
- https://skills.lc/n2g7/agent-skills/email-issue-fixer
- https://skills.pub/en/skills/sickn33-agentic-awesome-skills-email-issue-fixer
