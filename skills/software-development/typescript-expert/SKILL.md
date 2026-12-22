---
name: typescript-expert
description: "Use when hardening TypeScript types or tsconfig."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Typescript expert

## Pemicu (When to Use)

- Error tipe berulang: TS2xxx, "Type instantiation is excessively deep", "Expression produces a union type that is too complex".
- Butuh tipe nominal/opaque di batas API (UserId vs OrderId) atau tipe kondisional/mapped yang masih terbaca.
- Menyetel `tsconfig` (strict, `moduleResolution`, `paths`), project references monorepo, atau deklarasi `.d.ts` yang hilang.

**Bukan untuk:** internal bundler webpack/vite/rollup -> `typescript-build-expert`; migrasi ESM/CJS atau circular dependency berat -> `typescript-module-expert`; profiling performa kompiler -> `typescript-type-expert`.

## Alur kerja

1. Diagnosa dulu: `npx --no-install tsc --version`, `node -v`, `python3 scripts/ts_diagnostic.py .`, baca `package.json` dan `tsconfig.json`.
2. Klasifikasikan masalah (tipe domain, batas API, deklarasi hilang, performa tipe, konfigurasi) dan pilih perbaikan terkecil.
3. Terapkan: brand type untuk primitif domain, `import type` untuk siklus, batasi rekursi <=10, `interface extends` daripada irisan.
4. Verifikasi: `tsc --noEmit` dua kali (hasil sama), lalu `--extendedDiagnostics` untuk memastikan tidak ada ledakan instantiation.
5. Perbarui deklarasi (`declare module` ambient hanya bila perlu) dan catat error yang sengaja diredam.

## Perintah nyata

```bash
npx --no-install tsc --version
node -v
python3 scripts/ts_diagnostic.py .
npx --no-install tsc --noEmit --pretty false
npx --no-install tsc --showConfig | head -40
npx --no-install tsc --noEmit --extendedDiagnostics | grep -E 'Check time|Total time|Instantiations'
npx --no-install tsc --noEmit --generateTrace trace-dir
```

## Jebakan

- `npx tsc` tanpa `--no-install` bisa mengunduh paket npm bernama `tsc` yang tidak berhubungan; selalu `npx --no-install tsc`.
- `skipLibCheck: true` menyembunyikan error di `.d.ts` dependensi — boleh untuk library, jangan untuk kode aplikasi.
- Rekursi tipe kondisional tanpa batas -> "Type instantiation is excessively deep"; batasi ~10 level dan pakai accumulator.
- `type X = A & B` sering memicu distribusi berlebih; `interface X extends A, B` lebih murah dan memberi error lebih jelas.
- `paths` hanya berlaku saat kompilasi — runtime ESM butuh loader/alias terpisah, kalau tidak import gagal.
- Siklus impor tipe -> pakai `import type`; siklus nilai tetap butuh pemecahan modul.
- Type guard yang mengembalikan `boolean` bukan `x is T` tidak menyempitkan tipe; cek `never` pada switch exhaustive.
- Hindari type gymnastics bila solusi sederhana ada; mapped type kompleks di jalur hot path membebani `tsc` dan runtime tipe.
- Barrel export (`index.ts` yang re-export semua) memperbesar bundel dan memperlambat cek tipe; ekspor langsung dari modul asal.

## Aturan kerja

- Deep webpack/vite/rollup bundler internals → typescript-build-expert
- Complex ESM/CJS migration or circular dependency analysis → typescript-module-expert
- Type performance profiling or compiler internals → typescript-type-expert
- Match import style (absolute vs relative)
- Respect existing baseUrl/paths configuration
- Prefer existing project scripts over raw tools
- In monorepos, consider project references before broad tsconfig changes
- Resource: https://egghead.io/blog/using-branded-types-in-typescript
- Watch for: Type instantiation depth errors (limit recursion to 10 levels)
- Use `incremental: true` with `.tsbuildinfo` cache
- For monorepos: Use project references with `composite: true`
- Cause: Missing type export or circular dependency
- Fix priority:
- Resource: https://github.com/microsoft/TypeScript/issues/47663
- Quick fix with ambient declarations:
- For more details: [Declaration Files Guide](https://www.typescriptlang.org/docs/handbook/declaration-files/introduction.html)

## Perintah kunci

```
   # Core versions and configuration
   # --no-install: never download. Without a local TypeScript, plain `npx tsc` can fetch the unrelated "tsc" npm package.
   npx --no-install tsc --version
   node -v
   # Detect tooling ecosystem (prefer parsing package.json)
   node -e "const p=require('./package.json');console.log(Object.keys({...p.devDependencies,...p.dependencies}||{}).join('\n'))" 2>/dev/null | grep -E 'biome|eslint|prettier|vitest|jest|turborepo|nx' || echo "No tooling detected"
   # Check for monorepo (fixed precedence)
   (test -f pnpm-workspace.yaml || test -f lerna.json || test -f nx.json || test -f turbo.json) && echo "Monorepo detected"
   
```
```
// Create nominal types to prevent primitive obsession
type Brand<K, T> = K & { __brand: T };
type UserId = Brand<string, 'UserId'>;
type OrderId = Brand<string, 'OrderId'>;

// Prevents accidental mixing of domain primitives
function processOrder(orderId: OrderId, userId: UserId) { }
```
```
// Recursive type manipulation
type DeepReadonly<T> = T extends (...args: any[]) => any 
  ? T 
  : T extends object 
    ? { readonly [K in keyof T]: DeepReadonly<T[K]> }
    : T;

// Template literal type magic
type PropEventSource<Type> = {
  on<Key extends string & keyof Type>
    (eventName: `${Key}Changed`, callback: (newValue: Type[Key]) => void): void;
};
```

## Rujukan

- references/asli.md
- references/tsconfig-strict.json
- references/typescript-cheatsheet.md
- references/utility-types.ts
- scripts/ts_diagnostic.py

## Verifikasi

- Jalankan `scripts/ts_diagnostic.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.typescriptlang.org/tsconfig — arti semua opsi kompiler, termasuk `moduleResolution`
- https://www.typescriptlang.org/docs/handbook/2/narrowing.html — narrowing, type guard, `never` exhaustive
- https://github.com/microsoft/TypeScript/issues/47663 — error deklarasi hilang dan pola `declare module`
- https://www.typescriptlang.org/docs/handbook/declaration-files/introduction.html — menulis `.d.ts`
