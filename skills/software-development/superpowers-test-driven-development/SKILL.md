---
name: superpowers-test-driven-development
description: "Enforce red-green-refactor TDD before code."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [tdd, testing, red-green-refactor, unit-test, quality]
triggers:
  - akan menulis fitur atau bugfix dan perlu memaksa test lebih dulu
  - kode produksi sudah ditulis tanpa test yang gagal lebih dulu
  - perilaku test tidak jelas atau test lolos karena alasan yang salah
dependencies:
  - test runner proyek (pytest/jest/vitest/go test/phpunit dsb.)
  - akses menjalankan test secara lokal
metadata:
  hermes:
    category: software-development
    tags: [tdd, testing, red-green-refactor, unit-test]
    related_skills: [test-driven-development, systematic-debugging, bug-hunter]
---

# Superpowers TDD — tidak ada kode produksi tanpa test gagal lebih dulu

Inti disiplin: tulis test, **tonton gagal**, tulis kode minimal, tonton lulus,
refactor saat hijau. Jika tidak melihat test gagal, tidak ada bukti test menguji
hal yang benar. Melanggar huruf aturan sama dengan melanggar semangatnya.

## When to use

- Fitur baru, bug fix, refactor yang mengubah perilaku, atau perubahan kontrak.
- Test lama tidak meyakinkan; perlu test yang gagal karena fitur belum ada.
- Ingin membuktikan perbaikan bug benar-benar menguji bug sebelum memperbaiki kode.

**Bukan untuk:** prototipe sekali buang, kode yang dihasilkan tool, atau file
konfigurasi — tetapi bila ragu, tulis test dulu; "lewati TDD sekali ini" adalah
rasionalisasi. Untuk debugging tanpa hipotesis gunakan `systematic-debugging`.

## Langkah kerja

1. **RED** — tulis satu test untuk satu perilaku; nama jelas, assertion pada perilaku nyata (bukan mock).
2. **Verifikasi RED** — jalankan test; pastikan gagal karena fitur belum ada, bukan karena typo/import/error tak terduga.
3. **GREEN** — tulis kode minimal yang membuat test lulus; jangan menambah perilaku lain.
4. **Verifikasi GREEN** — jalankan test itu dan seluruh suite; semua lulus.
5. **REFACTOR** — bersihkan duplikasi/nama sambil tetap hijau; jalankan suite lagi.
6. Ulangi. Jangan menulis test berikutnya sebelum hijau.
7. Bila test langsung lulus: hapus dan tulis ulang, atau perbaiki test agar benar-benar menguji perubahan.
8. Hapus kode yang tidak diperlukan; "delete means delete", jangan disimpan sebagai referensi.

## Contoh

```javascript
// 1. RED: test gagal karena fitur belum ada
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };
  const result = await retryOperation(operation);
  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```

```bash
npm test -- retry.test.js   # harus GAGAL karena retryOperation belum ada
# ... tulis implementasi minimal ...
npm test                    # harus LULUS semua
```

## Edge case

- **Test lulus tanpa perubahan kode**: berarti test tidak menguji perilaku; periksa ulang atau tulis ulang.
- **Test error, bukan gagal**: perbaiki lingkungan/import/typo sebelum melanjutkan; RED yang benar adalah assertion gagal.
- **Bug fix**: tulis test reproduksi lebih dulu, lihat gagal pada kode lama, baru perbaiki.
- **Kode lama tanpa test**: tambahkan test karakterisasi untuk perilaku yang ada sebelum refactor.
- **Mock**: hindari bila memungkinkan; jangan pernah assertion pada perilaku mock.
- **Test terlalu besar**: pecah menjadi satu perilaku per test.
- **Refactor saat merah**: dilarang; kembali hijau dulu.

## Guardrail

- Jangan menghapus/mengubah test agar lulus; itu menyembunyikan kegagalan.
- Jangan menulis kode produksi sebelum test gagal terlihat (kecuali pengecualian yang disetujui eksplisit).
- Jangan mengklaim test lulus tanpa menjalankan suite setelah perubahan terakhir.
- Jangan menambah cakupan test yang tidak relevan; satu perilaku per putaran.

## Kriteria selesai

- Ada test baru yang terlihat gagal sebelum implementasi (keluaran disimpan/dikutip).
- Test dan suite penuh lulus setelah implementasi minimal.
- Refactor terakhir tetap hijau; tidak ada kode mati/sisa referensi.

## Sumber

- https://github.com/obra/superpowers/blob/main/skills/test-driven-development/SKILL.md
- https://gds-way.digital.cabinet-office.gov.uk/standards/test-driven-development.html
- https://tdd.mooc.fi/1-tdd/

## Referensi lokal

`writing-good-tests.md`, `references/asli.md`.
