---
name: fp-pragmatic
description: 'Use when adding fp-ts to TypeScript without pain.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [typescript, fp-ts, functional, option, taskeither, pragmatism]
triggers:
  - memutuskan apakah perlu fp-ts atau cukup optional chaining
  - menulis pipeline TaskEither/Either untuk error yang bertipe
  - tim TypeScript baru mulai adopsi functional programming
dependencies:
  - node >= 18 dan TypeScript >= 5
  - fp-ts 2.x (atau fp-ts/core 3.x) bila dipakai
  - strictNullChecks aktif di tsconfig
metadata:
  hermes:
    category: software-development
    tags: [typescript, fp-ts, functional, option, taskeither, pragmatism]
---

# fp-pragmatic — FP di TypeScript sebatas yang memberi nilai

Prinsipnya: bahasa sudah punya `?.`, `??`, `for...of`, `try/catch`. FP typed
(`Option`, `Either`, `TaskEither`) berguna ketika **error dan ketiadaan harus
terlihat di tipe** dan pipeline-nya panjang; untuk null check sederhana atau
loop dengan early exit, kode biasa lebih jelas. Target: 80/20, bukan menulis
Haskell di TypeScript.

## When to use

- Pipeline async yang bisa gagal di beberapa langkah dan error-nya perlu
  diketik (`TaskEither<AppError, Result>`), mis. fetch → parse → simpan.
- Ingin bounded/typed error di boundary (API client, service layer) tanpa
  lempar exception ke mana-mana.
- Menilai apakah adopsi fp-ts/Effect sepadan untuk basis kode atau tim.
- Perlu contoh konkret `pipe`, `Option`, `Either`, `TaskEither` yang tidak
  berlebihan.

**Bukan untuk:** mengganti semua `if`/loop dengan monad; proyek yang tidak
memakai `strictNullChecks` (perbaiki itu dulu); hot path yang butuh performa
maksimal tanpa benchmark; tim yang belum kenal FP dan deadline ketat —
mulai dari satu modul; menggantikan validasi runtime (Zod/io-ts) dengan tipe.

## Langkah kerja

1. Nyalakan `strict`/`strictNullChecks` di `tsconfig.json`. Tanpa itu `Option`
   dan `T | undefined` bercampur dan manfaat tipe hilang.

2. Pakai kode biasa bila memang cukup:

```ts
const city = user?.address?.city ?? 'Unknown'

// loop dengan early exit: lebih jelas daripada A.findFirst
function findFirst(items: Item[], predicate: (i: Item) => boolean): Item | null {
  for (const item of items) {
    if (predicate(item)) return item
  }
  return null
}
```

3. Pakai `Option` hanya di batas data yang memang "mungkin tidak ada", lalu
   segera keluar ke nilai biasa (`O.toNullable`/`getOrElse`) agar tidak menular:

```ts
import * as O from 'fp-ts/Option'
import { pipe } from 'fp-ts/function'

const city = pipe(
  O.fromNullable(user),
  O.flatMap(u => O.fromNullable(u.address)),
  O.map(a => a.city),
  O.getOrElse(() => 'Unknown')
)
```

4. Untuk operasi async yang gagal, pakai `TaskEither` (fp-ts 2.x):

```ts
import * as TE from 'fp-ts/TaskEither'
import { pipe } from 'fp-ts/function'

type User = { id: string; name: string }
const fetchUser = (id: string): TE.TaskEither<Error, User> =>
  TE.tryCatch(
    async () => {
      const res = await fetch(`/api/users/${id}`)
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      return (await res.json()) as User
    },
    (e) => (e instanceof Error ? e : new Error(String(e)))
  )

const program = pipe(
  fetchUser('42'),
  TE.map(u => u.name.toUpperCase()),
  TE.chain(name => TE.right({ name }))
)
// program(): Promise<Either<Error, { name: string }>>
```

   Di fp-ts 2.x kombinator bernama `chain`/`map`/`fold`/`orElse`; di
   `fp-ts/core` 3.x namanya `flatMap`. Cek versi yang terpasang sebelum
   menyalin contoh.

5. Biarkan `main` menjadi satu-satunya tempat efek: panggil `program()`,
   `E.fold` untuk error/sukses, dan lempar/log di situ. Jangan menyebar
   `TaskEither` ke kode UI tanpa alasan.

6. Ukur sebelum mengklaim performa. `A.reduce` tidak membuat array perantara,
   tetapi angka nyata bergantung runtime; benchmark hot path dengan data asli.

7. Dokumentasikan keputusan: modul mana yang memakai FP dan alasannya. Jika
   tim belum siap, batasi ke satu layer (mis. API client).

## Contoh

Pipeline dengan error bertipe:

```ts
import * as E from 'fp-ts/Either'

type AppError = { code: 'NOT_FOUND' | 'NETWORK'; message: string }
const parse = (s: string): E.Either<AppError, User> =>
  s ? E.right(JSON.parse(s)) : E.left({ code: 'NOT_FOUND', message: 'kosong' })

const msg = pipe(
  parse(raw),
  E.map(u => u.name),
  E.getOrElse(e => e.message)
)
```

## Edge case

- Membungkus `Promise` dua kali (`TaskEither` di dalam `async/await`) membuat
  kode sulit; pilih satu gaya per fungsi.
- `Either` untuk validasi form (banyak error) kurang nyaman; pakai library
  validasi atau `Validation` aplikatif.
- `JSON.parse` bisa melempar; bungkus di `tryCatch`/`Either` sebelum di-`map`.
- Bundle size: impor per-modul (`fp-ts/Option`) jangan `import * as fp from
  'fp-ts'`.
- `Option` dan `undefined` di API publik membingungkan konsumen; pilih satu
  representasi.
- Error yang ditangkap `tryCatch` bertipe `unknown`; normalisasi ke tipe
  error Anda.
- Tim tanpa FP: wajibkan review berpasangan untuk modul pertama.

## Guardrail

- Jangan menambah fp-ts untuk kasus yang `?.`/`??` selesaikan lebih jelas.
- Jangan mencampur `throw` dan `Either` dalam satu pipeline tanpa aturan.
- Jangan mengklaim "lebih aman" tanpa tipe error yang benar-benar diperiksa
  compiler dan tes.
- Jangan mengklaim performa tanpa benchmark; jangan mengoptimasi hot path
  dengan abstraksi baru.
- Jangan menghapus `try/catch` di boundary I/O eksternal.

## Kriteria selesai

- Satu modul/pipeline memakai FP dengan alasan tertulis (error typed/pipeline).
- `tsc --strict` lulus; error path teruji (unit test untuk `Left` dan `Right`).
- Kode biasa tetap dipakai di tempat yang lebih sederhana.
- Keputusan "pakai/tidak" dan batasnya terdokumentasi untuk tim.

## Sumber

- https://gcanti.github.io/fp-ts/modules/TaskEither.ts — TaskEither, konstruktor, combinator
- https://gcanti.github.io/fp-ts/guides/ — panduan praktis fp-ts
- `references/asli.md`, `references/detailed-guide.md` — panduan "when not to use FP"
