# shadcn/ui

Pakai komponen yang ada sebelum menulis markup sendiri.
```bash
npx shadcn@latest info                 # konteks proyek: framework, base/radix, preset
npx shadcn@latest search <kata>        # registry (termasuk komunitas) sebelum bikin custom
npx shadcn@latest docs button dialog   # dokumentasi komponen
npx shadcn@latest add button card dialog
npx shadcn@latest add button --dry-run         # daftar berkas terdampak
npx shadcn@latest add button --diff a.tsx      # delta upstream vs lokal per berkas
```

## Aturan tetap

- `gap-*` dengan `flex`, bukan `space-x-*`/`space-y-*`.
- `size-10` bila lebar = tinggi, bukan `w-10 h-10`.
- Warna semantik (`bg-primary`, `text-muted-foreground`), bukan `bg-blue-500`/`dark:` manual.
- `truncate`, bukan tiga kelas overflow sekaligus.
- Item selalu di dalam Group (`SelectItem`→`SelectGroup`, `DropdownMenuItem`→`DropdownMenuGroup`).
- Trigger custom: `asChild` (radix) atau `render` (base) sesuai field `base` dari `info`.
- Dialog/Sheet/Drawer wajib `*Title` (boleh `sr-only`); `Avatar` wajib `AvatarFallback`.
- Validasi: `data-invalid` di `Field`, `aria-invalid` di kontrol; disabled: `data-disabled` + `disabled`.
- Tombol dalam input pakai `InputGroup` + `InputGroupAddon`; pending = `Spinner` + `data-icon` + `disabled`.
- Toast lewat `sonner`; pemisah pakai `Separator`, bukan `<hr>`.

## Jebakan

- `--overwrite` hanya dengan persetujuan; tanpa itu pakai `--diff` dan putuskan per berkas.
- Ganti preset bisa menghapus editan lokal: tanya **reinstall / merge / skip** lebih dulu.
