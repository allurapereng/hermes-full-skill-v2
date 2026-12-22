---
name: fp-async
description: 'Use when async TypeScript needs TaskEither, not try/catch.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [fp-ts, typescript, taskeither, async, error-handling, functional]
triggers:
  - try/catch bersarang di kode async TypeScript
  - merangkai fetch lalu validasi lalu simpan dengan error handling
  - refactor Promise<T> menjadi TaskEither<Error, T>
dependencies:
  - fp-ts >= 2.16 (npm)
  - typescript >= 5
metadata:
  hermes:
    category: software-development
    tags: [fp-ts, typescript, taskeither, async, error-handling]
---

# fp-async — TaskEither untuk alur async TypeScript

`TaskEither<E, A>` adalah fungsi `() => Promise<Either<E, A>>`: jalur kanan
(`Right`) membawa nilai sukses, jalur kiri (`Left`) membawa error. Kegagalan
pertama menghentikan pipeline, sehingga `try/catch` bersarang hilang.

## When to use

- Kode async TypeScript punya `try/catch` berlapis atau error handling bercampur
  dengan happy path.
- Perlu merangkai beberapa panggilan yang bisa gagal (fetch → parse → validasi →
  simpan) dan berhenti di kegagalan pertama.
- Review PR: diminta mengubah `Promise<T>` menjadi `TaskEither<Error, T>`.

**Bukan untuk:** kode sinkron murni (pakai `Either`), retry/backoff panjang
(pakai library retry), atau proyek tanpa fp-ts — jangan menambah dependensi
hanya untuk satu fungsi; pakai pola `Result` manual.

## Langkah kerja

1. Pastikan dependensi ada: `npm i fp-ts` dan cek versi di `package.json`. API di
   bawah ini untuk fp-ts 2.x; fp-ts 3/Effect punya API berbeda.
2. Bungkus panggilan yang bisa melempar dengan `TE.tryCatch`, dan normalisasi
   error non-`Error`:

```ts
import * as TE from "fp-ts/TaskEither";
import * as E from "fp-ts/Either";
import { pipe } from "fp-ts/function";

const fetchUser = (id: string): TE.TaskEither<Error, User> =>
  TE.tryCatch(
    async () => {
      const r = await fetch(`/api/users/${id}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return (await r.json()) as User;
    },
    (e) => (e instanceof Error ? e : new Error(String(e))),
  );
```

3. Rangkai dengan `pipe` + `TE.chain` (berhenti di `Left` pertama) dan `TE.map`
   untuk mengubah nilai sukses:

```ts
const loadProfile = (id: string) =>
  pipe(
    fetchUser(id),
    TE.chain((u) => fetchOrders(u.id)),
    TE.map(([orders, u]) => ({ ...u, orders })),
  );
```

4. Tangani error di ujung: `TE.orElse` untuk fallback, `TE.fold` untuk
   mengembalikan nilai biasa (bukan `Either`).
5. Eksekusi hanya di edge (route handler / `main`), lalu konsumsi `Either`:

```ts
const result = await loadProfile("42")();
if (E.isLeft(result)) {
  log(result.left);
  return res.status(502).json({ error: result.left.message });
}
res.json(result.right);
```

6. Verifikasi: `npx tsc --noEmit` bersih, plus satu tes sukses dan satu tes gagal
   (mock fetch 500) yang membuktikan cabang `Right` vs `Left`.

## Pemetaan cepat

| Async biasa | fp-ts |
|---|---|
| `p.then(f)` | `TE.map(f)` |
| `p.then(f)` yang bisa throw | `TE.tryCatch` / `TE.chain` |
| `try { await p } catch (e)` | `TE.tryCatch` |
| `catch` dengan nilai pengganti | `TE.orElse` |
| `await` di dalam callback | ubah callback jadi `TE.tryCatch` |

Validasi input tanpa melempar: `TE.fromPredicate(pred, () => new Error("id invalid"))`.

## Edge case

- Jangan membungkus fungsi yang sudah mengembalikan `TaskEither` dengan
  `tryCatch` — hasilnya `TaskEither<Error, TaskEither<...>>`.
- `tryCatch` menangkap rejection dari thunk async, tetapi tidak menangkap throw
  di luar thunk; jangan menaruh kode efek samping di luar.
- Error non-`Error` harus dinormalisasi agar `result.left.message` aman.
- Dua kegagalan berurutan: `TE.chain` berhenti di yang pertama; kalau perlu
  mengumpulkan semua error, pakai `Either` dengan `Applicative` (`sequenceT`).

## Guardrail

- Satu pipeline tidak boleh mencampur `throw` dan `Either`.
- Semua kegagalan masuk ke `Left`; jangan menelan error dengan `catch {}`.
- Jangan membocorkan `TaskEither` ke komponen UI — konsumsi di edge.

## Kriteria selesai

- `tsc --noEmit` bersih dan tidak ada `try/catch` bersarang di jalur yang diubah.
- Tes sukses dan gagal lulus, menunjukkan `Right` dan `Left`.
- Tidak ada dependensi baru selain fp-ts.

## Sumber

- https://gcanti.github.io/fp-ts/modules/TaskEither.ts.html
- https://grossbart.github.io/fp-ts/recipes/interoperability.html
- https://rlee.dev/practical-guide-to-fp-ts-part-3
