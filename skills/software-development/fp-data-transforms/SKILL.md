---
name: fp-data-transforms
description: 'Use when reshaping data with fp-ts and native methods.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Fp data transforms

## When to use

- Transformasi harian di TypeScript: reshape respons API, merge default, `groupBy`/`countBy`/`sumBy`, akses nested null-safe, agregasi.
- Rangkaian langkah yang masing-masing bisa gagal/kosong (profile -> settings -> theme) dan ingin tipenya dilacak `Option`/`Either`.
- Ingin pola praktis, bukan loop tingkat rendah, dan perlu memutuskan kapan `.map/.filter/.reduce` sudah cukup vs kapan fp-ts layak.
- Bukan untuk: arsitektur efek/IO besar (pakai `fp-async`), atau optimasi hot path yang butuh benchmark khusus.

## Alur kerja

1. Tentukan bentuk input dan output (interface), lalu cek apakah transformasi satu langkah atau berantai.
2. Pilih alat:
   - **Native** bila `.map()`, `.filter()`, `.reduce()` cukup; satu-off; tim familiar; optional chaining sudah menutupi null-safety.
   - **fp-ts** bila berantai dan tiap langkah bisa kosong/gagal; butuh komposisi reusable; error type-safe; pipeline kompleks.
   - **Utility domain** untuk `groupBy`, `countBy`, `sumBy`, atau pola yang berulang.
3. Tulis fungsi murni kecil (`calculateOrderTotal`, mapper) lalu komposisi dengan `pipe`.
4. Untuk akses nested pakai `A.findFirst` + `O.flatMap` + `O.fromNullable` + `O.getOrElse`.
5. Perhatikan performa: chaining `.filter().map()` membuat array perantara; di hot path gabung dengan `reduce` satu pass.
6. Tambahkan tipe eksplisit dan uji kasus kosong/gagal, bukan hanya happy path.

## Perintah kunci

```ts
import { pipe } from 'fp-ts/function';
import * as A from 'fp-ts/Array';
import * as O from 'fp-ts/Option';
import { groupBy } from 'fp-ts/Array';   // cek versi fp-ts yang terpasang

interface Order {
  id: string;
  customerId: string;
  customerName: string;
  items: Array<{ name: string; price: number; quantity: number }>;
  date: string;
}

interface CustomerOrderSummary {
  customerId: string;
  customerName: string;
  orderCount: number;
  totalSpent: number;
  orders: Order[];
}

const calculateOrderTotal = (order: Order): number =>
  order.items.reduce((sum, item) => sum + item.price * item.quantity, 0);

const groupOrdersByCustomer = (orders: Order[]): CustomerOrderSummary[] => {
  const grouped = groupBy((order: Order) => order.customerId)(orders);

  return Object.entries(grouped).map(([customerId, customerOrders]) => ({
    customerId,
    customerName: customerOrders[0].customerName,
    orderCount: customerOrders.length,
    totalSpent: customerOrders.reduce(
      (sum, order) => sum + calculateOrderTotal(order),
      0
    ),
    orders: customerOrders,
  }));
};
```

```ts
// Native is fine here
const activeUserNames = users
  .filter(u => u.isActive)
  .map(u => u.name);
```

```ts
// fp-ts shines here
const result = pipe(
  users,
  A.findFirst(u => u.id === userId),
  O.flatMap(u => O.fromNullable(u.profile)),
  O.flatMap(p => O.fromNullable(p.settings)),
  O.map(s => s.theme),
  O.getOrElse(() => 'default')
);
```

```bash
npm install fp-ts
npx tsc --noEmit              # cek tipe sebelum menjalankan
npx tsx verify.ts             # jalankan contoh: groupOrdersByCustomer([...]) harus mengeluarkan total benar
```

## Jebakan

- **Chaining membuat array perantara**: `arr.filter().map()` alokasi dua array; di hot path pertimbangkan `reduce` satu pass.
- **`groupBy` mengembalikan objek berkunci string** — urutan/`Object.entries` dan key `__proto__` perlu hati-hati; jangan andalkan urutan.
- **`O.getOrElse` evaluasi eager** untuk nilai argumen; kalau fallback mahal pakai `O.getOrElseW`/thunk sesuai API versi.
- **`A.findFirst` mengembalikan `Option`, bukan `undefined`** — jangan bandingkan `=== undefined`; pakai `O.isSome`/`isNone`.
- **`pipe` bukan komposisi otomatis**: urutan argumen penting; tipe data harus cocok di tiap langkah.
- **Jangan pakai fp-ts untuk satu `.map()`** — overhead abstraksi tanpa manfaat; tim yang tak akrab akan melawan.
- `groupBy` tidak ada di semua versi fp-ts; bila import gagal, cek modul (`Array` vs `NonEmptyArray`) atau tulis `reduce` map.
- `flatMap` nested option butuh `O.fromNullable` di setiap level; lupa satu level → tipe `Option<Option<T>>`.
- Uji data kosong: `customerOrders[0].customerName` melempar bila grup kosong (tak terjadi dari `groupBy`, tapi terjadi bila sumber lain).

## Verifikasi

- `npx tsc --noEmit` bersih (tidak ada `any` implicit di contoh).
- `groupOrdersByCustomer` pada 2 order pelanggan sama → `orderCount: 2`, `totalSpent` sama dengan jumlah manual.
- Kasus nested hilang: `users` tanpa profil → `result === 'default'`, bukan exception.
- Kasus salah: `groupBy` menerima `undefined` sebagai key → periksa keluaran tidak menggabungkan pelanggan berbeda secara diam-diam.

## Sumber

- https://gcanti.github.io/fp-ts/
- https://gcanti.github.io/fp-ts/modules/Array.ts.html
- https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/reduce
- https://remedajs.com/
