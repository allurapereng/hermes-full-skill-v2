---
name: decision-questionnaire
description: "Use when drafting a questionnaire for someone else."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [questionnaire, decision, discovery, async, mattpocock]
triggers:
  - "bikin kuesioner untuk orang lain isi"
  - "keputusan macet karena butuh jawaban pihak lain"
  - "pertanyaan untuk meeting discovery async"
  - "to-questionnaire / decision-questionnaire"
dependencies: [write_file]
metadata:
  hermes:
    category: productivity
---

# Decision Questionnaire

Mengubah hal yang tidak bisa dijawab user sendiri menjadi **kuesioner** Markdown yang
diberikan ke satu orang (diisi async) atau diisi bersama dalam rapat. Penerima memegang
pengetahuan yang user kurang; kuesioner menariknya keluar.

Port dari `to-questionnaire` milik mattpocock/skills (MIT).

## When to use

- Keputusan tertahan oleh fakta/penilaian yang dipegang orang lain (expert, stakeholder, vendor, ops).
- User bilang "saya perlu tanya X soal ini" atau terus menunda keputusan menunggu input orang.
- Menyiapkan rapat di mana jawaban spesifik harus pulang.
- Perlu dokumen serah-terima yang bisa diisi penerima tanpa kehadiran user.

**Bukan untuk:** jawaban yang bisa dicari sendiri dari kodebase/docs/web (cari dulu);
wawancara user soal substansi (user tidak tahu — itu intinya); form HR/survey massal.

## Prinsip inti: interview the send, not the subject

User tidak bisa menjawab pertanyaan substansi, tapi **selalu** bisa menjawab soal pengiriman.
Dua pertukaran singkat saja:

1. **Siapa penerimanya?** Peran, keahlian, hubungan dengan user. Menentukan tone dan seberapa
   banyak konteks yang harus dibawa. Selesai bila tahu apa yang penerima tahu dan user tidak.
2. **Apa yang dibutuhkan kembali?** Keputusan/fakta spesifik yang tidak bisa user selesaikan
   sendiri. Selesai bila ada daftar konkret hal yang harus bisa user putuskan setelahnya.

Lalu **tulis kuesioner**: pertanyaan diarahkan ke celah antara pengetahuan penerima dan
kebutuhan user. Tulis ke `decision-questionnaire-<slug>.md` di direktori kerja dan laporkan
path absolutnya. Selesai bila file ada dan tiap item langkah 2 tercakup minimal satu pertanyaan.

## Struktur dokumen

Kerangka **discovery questionnaire**: user kurang konteks, penerima memegangnya. Urutkan
paling penting dulu (async bisa hanya satu putaran); kelompokkan dengan heading `##` per tema
bila pertanyaan banyak.

```markdown
# <Judul kuesioner>

**Purpose:** kenapa kuesioner ini ada dan keputusan apa yang bergantung padanya.

**From:** <user> · **To:** <penerima> · **How your answers will be used:** <ke mana jawabannya>

## Context

Satu paragraf orientasi untuk penerima yang tidak ada di kepala user. Cukup untuk menjawab
baik, bukan satu halaman.

## How to answer

Batas waktu dan perkiraan effort. Jawaban parsial dan "I don't know" berguna: tandai yang
tidak yakin daripada melewatinya.

## <Tema>

### <Satu pertanyaan — satu ide, jangan majemuk>

_Why this matters: <satu baris, hanya bila pertanyaan bisa disalahpahami atau memancing jawaban asal>._

>

## Anything else?

Pertanyaan penutup: ada yang tidak kami tanyakan tapi perlu kami tahu?
```

Setiap pertanyaan punya stub jawaban (`>`) tepat di bawahnya.

## Langkah kerja

1. **Cek dulu apakah bisa dicari sendiri.** Baca kodebase/docs/web; hanya pertanyaan yang
   benar-benar di kepala orang lain yang masuk kuesioner.
2. **Tanya dua hal di atas** (penerima, kebutuhan). Jangan menggrill user soal substansi.
3. **Petakan item → pertanyaan.** Tiap item langkah 2 harus punya minimal satu pertanyaan;
   tandai bila satu item butuh dua.
4. **Tulis** pakai template; paling penting paling atas; satu ide per pertanyaan; hanya
   pertanyaan ambigu yang diberi "why this matters".
5. **Cek ulang**: jumlah pertanyaan, urutan, stub jawaban, konteks tidak bertele-tele.
6. **Laporkan** path absolut + 2-3 pertanyaan terpenting yang perlu dijawab lebih dulu.

## Contoh

```markdown
### Berapa beban puncak yang harus ditanggung saat peluncuran?

_Why this matters: ini menentukan apakah kita provision burst sekarang atau menunda._

>
```

## Edge case

- **User meminta pertanyaan yang jawabannya ada di repo** → jawab sendiri dulu, jangan
  dibebankan ke penerima.
- **Penerima tidak teknis** → kurangi jargon, tambah konteks; jangan turunkan ketepatan.
- **Pertanyaan majemuk** ("berapa banyak dan seberapa sering?") → pecah dua.
- **Pertanyaan kritis di bagian akhir** → pindah ke atas; penerima async sering berhenti di tengah.
- **Lebih dari 8 pertanyaan** → kelompokkan tema; pertimbangkan putaran kedua.
- **Jawaban "I don't know"** → tetap berguna; jangan hapus opsi itu dari instruksi.

## Guardrail

- Jangan mengisi jawaban sendiri atas nama penerima.
- Jangan menaruh data sensitif/rahasia yang tidak perlu di dokumen yang akan dibagikan.
- Jangan menyusun pertanyaan yang menghakimi atau menggiring ke satu opsi.

## Kriteria selesai

- [ ] Peran/pengetahuan penerima dan outcome yang dibutuhkan tertangkap sebelum draf.
- [ ] Setiap item langkah 2 tercakup minimal satu pertanyaan.
- [ ] Pertanyaan satu ide, urut penting-dulu, ada stub jawaban.
- [ ] File tertulis dan path absolut dilaporkan.

## Sumber

- https://raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/to-questionnaire/SKILL.md
