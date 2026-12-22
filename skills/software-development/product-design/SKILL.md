---
name: product-design
description: 'Use when designing Apple-level product UX systems.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [product-design, design-system, tokens, ux, accessibility]
triggers:
  - "merancang design system: token, komponen, pola layar"
  - "menerjemahkan user journey jadi layar dan state"
  - "review UX, kontras, dan aksesibilitas keyboard"
dependencies:
  - "WCAG 2.2 AA sebagai target minimum"
  - "opsional: @axe-core/cli untuk audit halaman"
metadata:
  hermes:
    category: software-development
---

# Product design

## When to Use

- Merancang design system produk: token warna/tipografi/spacing/motion/radius + komponen atom→molecule→organism.
- Menerjemahkan journey (entry → context → action → feedback → outcome → next) menjadi layar, state, dan pola empty/loading/error.
- Review UX/aksesibilitas: kontras, urutan fokus keyboard, zoom, motion reduction.
- Handoff token/komponen ke engineer atau audit kepatuhan token pada kode.

- Bukan untuk: menulis komponen frontend (pakai `frontend-patterns`), memilih gaya visual/dekorasi tertentu (pakai skill kategori `design`), atau riset pasar/kompetitor (pakai `market-research`/`competitive-platform-analysis`).

## Alur kerja

1. Tulis intent satu kalimat + daftar layar dan state yang harus ada.
2. Inventaris token: `rg -n --glob '*.{css,scss,ts,tsx}' '#[0-9A-Fa-f]{6}' src | head -40` untuk menemukan raw hex yang belum jadi token.
3. Petakan journey 6 langkah (Entry, Context, Action, Feedback, Outcome, Next); pastikan tiap aksi punya feedback langsung.
4. Definisikan state wajib sebelum komponen: default, hover, focus-visible, active, disabled, loading, error, empty.
5. Cek kontras dengan script di bawah (WCAG AA: 4.5:1 teks normal, 3:1 teks besar/komponen UI).
6. Susun struktur `design-system/` (`tokens/`, `components/`, `patterns/`, `guidelines/`) dan tulis aturan yang bisa diuji.
7. Verifikasi keyboard-only, zoom 200%, `prefers-reduced-motion`, label panjang, dan empty state.

## Alur

- **Simplicidade radical** — remova tudo que nao e essencial
- **Honestidade material** — cada elemento existe por uma razao
- **Menos e mais** — restraint e uma decisao de design
- **Coerencia sistemica** — tudo faz parte de um sistema unico
- **Detalhes importam** — o usuario sente, mesmo sem notar
- **Funcao define forma** — a estetica serve ao proposito
- **Durabilidade** — design que envelhece bem
- **Acessibilidade como padrao** — nao como adicional
- **Continuidade entre telas** — experiencia unificada
- **Surpresa deleitosa** — o inesperado que encanta
- Entry Point (como o usuario chega)
- Context (o que o usuario sabe/quer)

## Aturan kerja

- Use para transformar uma jornada de produto em telas, estados de interação e componentes consistentes.
- The task is unrelated to product design
- A simpler, more specific tool can handle the request
- The user needs general-purpose assistance without domain expertise
- **Carga cognitiva zero** — o usuario nunca deve pensar
- **Affordances claras** — o que e clicavel parece clicavel
- **Feedback imediato** — toda acao tem resposta visual
- **Erros previnem-se** — design que impossibilita erros
- Uma frase impactante
- Uma imagem que mostra o resultado
- CTA: "Comecar" (nao "Criar conta")
- Deixe o usuario experimentar algo real
- Formulario minimo (email apenas)
- Progresso visivel (1 de 3)
- Max 3 perguntas
- Visual, nao texto

## Perintah kunci

```
design-system/
├── tokens/
│   ├── colors.json       # paleta completa com semantica
│   ├── typography.json   # escala tipografica
│   ├── spacing.json      # grid e espacamento
│   ├── shadows.json      # elevacao e profundidade
│   ├── motion.json       # duracao e easing
│   └── radius.json       # bordas arredondadas
├── components/
│   ├── atoms/            # Button, Input, Icon, Badge
│   ├── molecules/        # Card, Form, NavItem
│   └── organisms/        # Header, Sidebar, Modal
├── patterns/
│   ├── onboarding.md     # primeiro acesso
│   ├── empty-states.md   # estados vazios
│   ├── loading.md        # estados de carregamento
│   └── errors.md         # tratamento de erros
└── guidelines/
    ├── voice-tone.md     # voz e tom
    ├── imagery.md        # fotografia e ilustracao
    └── accessibility.md  # WCAG 2.1 AA
```
```
1. Entry Point (como o usuario chega)
2. Context (o que o usuario sabe/quer)
3. Action (o que o usuario faz)
4. Feedback (resposta imediata do sistema)
5. Outcome (o que o usuario conseguiu)
6. Next Step (o que vem depois naturalmente)
```
```
Tela 1: Promessa — "O que voce vai conseguir"
  - Uma frase impactante
  - Uma imagem que mostra o resultado
  - CTA: "Comecar" (nao "Criar conta")

Tela 2: Acao imediata — primeiro valor antes de cadastro
  - Deixe o usuario experimentar algo real
  - Formulario minimo (email apenas)
  - Progresso visivel (1 de 3)

Tela 3: Personalizacao — "Me conte sobre voce"
  - Max 3 perguntas
  - Visual, nao texto
  - Pula disponivel sempre

Tela 4: Momento Aha — primeiro sucesso real
  - O usuario faz algo que funciona
  - Celebracao genuina (nao excessiva)
  - "Voce acabou de [acao de valor]"
```

## Rujukan

- references/asli.md

## Jebakan

- Raw hex di komponen = token drift; grep dulu sebelum menambah token.
- Ambang kontras 4.5:1 (normal) dan 3:1 (besar/UI); jangan mengandalkan warna saja untuk status.
- `outline: none` tanpa pengganti `:focus-visible` menghapus akses keyboard.
- Animasi harus menghormati `prefers-reduced-motion`.
- Token contoh (brand Auri) bukan identitas existing; adaptasi dan uji kontras nyata.
- Empty/loading/error state sering dilupakan; desain dari state, bukan hanya happy path.
- Hitung kontras terhadap background sebenarnya (termasuk overlay/opacity), bukan latar putih asumsi.
- Panduan yang hanya berisi adjektiva tidak bisa diuji; ikat ke token, angka, atau contoh.

## Verifikasi
- Jalankan pemeriksa kontras 2× pada pasangan token yang sama; angka harus stabil.
- Uji halaman dengan `npx @axe-core/cli http://localhost:3000 --exit`; 0 violation sebelum dianggap selesai.
- Uji satu halaman dengan keyboard saja: urutan fokus terlihat dan tidak trapped.
- Uji kasus sengaja salah (pasangan kontras rendah / focus dihapus) dan pastikan gerbang menandainya.

```bash
python3 - <<'PY'
def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
print(ratio('#111827', '#FFFFFF'))
PY
```

## Sumber
- https://developer.apple.com/design/human-interface-guidelines/
- https://www.w3.org/TR/WCAG22/
- https://www.designtokens.org/
- https://www.nngroup.com/articles/ten-usability-heuristics/

## Rujukan
- `references/asli.md` — panduan lengkap dan 10 heuristik asli.
