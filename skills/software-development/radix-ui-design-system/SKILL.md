---
name: radix-ui-design-system
description: "Use when building accessible React UI with Radix."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [radix, react, accessibility, design-system, tailwind, wcag]
triggers: ["build a design system on Radix primitives", "accessible dialog or dropdown in React", "Radix Select with React Hook Form", "keyboard focus and aria labels for a menu", "theme Radix components with CSS variables"]
metadata:
  hermes:
    category: software-development
---

# Radix UI design system

Unstyled, accessible React primitives (Dialog, DropdownMenu, Select, Tabs, Tooltip, …) plus a token
layer for theming. Radix supplies behavior and ARIA; styling stays yours (CSS variables, Tailwind).
Requires React 16.8+ (hooks).

## When to use

- Creating a custom design system or component library on Radix primitives.
- Implementing complex interactive components (Dialog, Dropdown, Tabs, Select) with correct focus
  management, keyboard behavior, and ARIA.
- Migrating from styled component libraries to unstyled primitives, or theming with CSS variables/
  Tailwind.
- Targeting WCAG 2.1 AA/AAA; need full control over behavior and styling.
- Bukan untuk: komponen siap pakai tanpa styling (pakai shadcn/ui, Mantine); halaman statis tanpa
  interaktivitas; proyek non-React; butuh komponen untuk framework selain React.

## Alur kerja

1. Inventaris komponen & behavior yang dibutuhkan (dialog, menu, select, toast, …).
2. Pasang paket per-primitive; jangan satu bundel raksasa.
3. Susun komponen di atas primitive: `Root` → `Trigger` → `Portal` → `Content` → `Item`.
4. Kendalikan state bila perlu (`open`/`onOpenChange`, `value`/`onValueChange`).
5. Beri nama aksesibel: `aria-label` pada trigger ikon, `Dialog.Title`/`Dialog.Description` selalu ada.
6. Theme dengan CSS variables; jangan hardcode warna di komponen.
7. Uji keyboard + screen reader + axe; cek `tsc --noEmit`.

## Perintah nyata

```sh
npm i @radix-ui/react-dialog @radix-ui/react-dropdown-menu @radix-ui/react-select
npm i -D vitest @testing-library/react @testing-library/user-event jest-axe
npx tsc --noEmit
npx vitest run
npx shadcn@latest add dialog        # hanya jika memilih lapisan shadcn/ui
```

```tsx
import * as Dialog from '@radix-ui/react-dialog';

export function ConfirmDialog() {
  return (
    <Dialog.Root>
      <Dialog.Trigger asChild>
        <button className="btn">Delete</button>
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="overlay" />
        <Dialog.Content className="content" aria-describedby="confirm-desc">
          <Dialog.Title>Delete item?</Dialog.Title>
          <Dialog.Description id="confirm-desc">This cannot be undone.</Dialog.Description>
          <Dialog.Close asChild><button>Cancel</button></Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
```

Menu dengan ikon (contoh lengkap di `examples/dropdown-example.tsx`):

```tsx
<DropdownMenu.Trigger asChild>
  <button className="icon-button" aria-label="Actions"><DotsHorizontalIcon /></button>
</DropdownMenu.Trigger>
<DropdownMenu.Portal>
  <DropdownMenu.Content align="end">
    <DropdownMenu.Item>Edit</DropdownMenu.Item>
    <DropdownMenu.Separator />
    <DropdownMenu.Item className="text-red-500">Delete</DropdownMenu.Item>
  </DropdownMenu.Content>
</DropdownMenu.Portal>
```

## Jebakan

- Trigger ikon tanpa `aria-label` → tombol tak bernama di screen reader.
- `Dialog.Content` tanpa `Dialog.Title` → Radix memperingatkan dan a11y gagal.
- `asChild` meneruskan props ke anak; anak harus satu elemen yang menerima ref.
- Menu item yang hanya ikon butuh teks tersembunyi/label, bukan sekadar ikon.
- `Portal` tanpa stacking/overlay styling membuat konten tampak "di belakang" aplikasi.
- Fokus yang direbut paksa (`autoFocus` manual) merusak urutan Tab; biarkan Radix mengelola.
- Hanya menguji dengan mouse: keyboard (Esc, Arrow, Tab) adalah bagian dari kontrak.

## Verifikasi

- `npx tsc --noEmit` bersih; `npx vitest run` lulus.
- Uji dengan keyboard saja: buka, navigasi, Esc menutup, fokus kembali ke trigger.
- `axe` pada render komponen: 0 violation untuk peran/aria yang disentuh.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/detailed-guide.md
- examples/README.md, examples/dialog-example.tsx, examples/dropdown-example.tsx
- templates/component-template.tsx.template

## Sumber

- [Radix Primitives — Introduction](https://www.radix-ui.com/primitives/docs/overview/introduction)
- [Radix Primitives — Dialog](https://www.radix-ui.com/primitives/docs/components/dialog)
- [Radix Themes — Getting started](https://www.radix-ui.com/themes/docs/overview/getting-started)
