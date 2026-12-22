---
name: react-component-performance
description: "Use when profiling or fixing slow React re-renders."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - react
  - performance
  - profiling
  - rendering
triggers:
  - komponen React lambat atau re-render berlebihan
  - perlu ukur render dengan React DevTools Profiler
  - perbaiki list lag, handler tidak stabil, atau derived work di render
dependencies:
  - React DevTools
  - react 18+
metadata:
  hermes:
    category: software-development
---

# React component performance

## When to use

- "dashboard saya re-render tiap detik" — isolasi state yang berdetak dari subtree berat.
- "list 1000 baris lag saat scroll" — ukur, pecah row, memo, virtualisasi.
- "handler baru tiap render membatalkan memo" — stabilkan dengan `useCallback`.
- Perlu baseline dan bukti render sebelum/sesudah optimasi.

Bukan untuk: tuning network/bundle/SSR (pakai web-performance-optimization), atau masalah backend/latensi API.

## Alur kerja

1. Reproduksi atau deskripsikan perlambatan; catat interaksi pemicu dan baseline durasi/jumlah render.
2. Identifikasi pemicu re-render: update state, props churn, effect, timer, scroll, input, animasi.
3. Buka React DevTools → **Profiler**, **Record**, lakukan interaksi lambat, **Stop**.
4. Baca **Flamegraph** (bar komponen >~16 ms = kandidat) dan **Ranked chart** (urut self render time).
5. Terapkan satu optimasi per iterasi: pisahkan state cepat ke anak, stabilkan props/handler, memo leaf, kurangi kerja mahal.
6. Rekam ulang dan bandingkan jumlah/durasi render dengan baseline; lanjutkan hanya bila ada perbaikan terukur.
7. Untuk list panjang: row memo dengan props sempit, window/virtualize, hindari merender item tersembunyi.
8. Cek ulang correctness: behavior, key, dan dependency effect tidak berubah.

```bash
npm run dev
# buka React DevTools Profiler di browser, rekam interaksi lambat, bandingkan ranked chart
```

## Langkah profiler (dari sumber)

- Open **React DevTools → Profiler** tab.
- Click **Record**, perform the slow interaction, then **Stop**.
- Switch to **Flamegraph** view; any bar labeled with a component and time > ~16 ms is a candidate.
- Use **Ranked chart** to sort by self render time and target the top offenders.
- Apply one optimization at a time, re-record, and compare render counts and durations against the baseline.
- Workflow
- Checklist

## Aturan kerja

- When the user asks to profile or improve a slow React component.
- When you need to reduce re-renders, list lag, or expensive render work in React UI.
- Measure: use React DevTools Profiler or log renders; capture baseline.
- Find churn: identify state updated on a timer, scroll, input, or animation.
- Split: move ticking state into a child; keep heavy lists static.
- Memoize: wrap leaf rows with `memo` only when props are stable.
- Stabilize props: use `useCallback`/`useMemo` for handlers and derived values.
- Style/layout: watch for expensive layout thrash or large Markdown/diff renders.
- **Split rows**: extract list rows into memoized components with narrow props.
- **Defer heavy rendering**: lazy-render or collapse expensive content until expanded.
- Do not treat the output as a substitute for environment-specific validation, testing, or expert review.
- Stop and ask for clarification if required inputs, permissions, safety boundaries, or success criteria are missing.

## Perintah kunci

```
// ❌ Before – entire parent (and list) re-renders every second
function Dashboard({ items }: { items: Item[] }) {
  const [tick, setTick] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setTick(t => t + 1), 1000);
    return () => clearInterval(id);
  }, []);
  return (
    <>
      <Clock tick={tick} />
      <ExpensiveList items={items} /> {/* re-renders every second */}
    </>
  );
}

// ✅ After – only <Clock> re-renders; list is untouched
function Clock() {
  const [tick, setTick] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setTick(t => t + 1), 1000);
    return () => clearInterval(id);
  }, []);
  return <span>{tick}s</span>;
}

function Dashboard({ items }: { items: Item[] }) {
  return (
    <>
      <Clock />
      <ExpensiveList items={items} />
    </>
  );
}
```
```
// ❌ Before – new handler reference on every render busts Row memo
function List({ items }: { items: Item[] }) {
  const handleClick = (id: string) => console.log(id); // new ref each render
  return items.map(item => <Row key={item.id} item={item} onClick={handleClick} />);
}

// ✅ After – stable handler; memo can skip parent-driven re-renders when props compare equal; state/context can still re-render Row
const Row = memo(({ item, onClick }: RowProps) => (
  <li><button type="button" onClick={() => onClick(item.id)}>{item.name}</button></li>
));

function List({ items }: { items: Item[] }) {
  const handleClick = useCallback((id: string) => console.log(id), []);
  return items.map(item => <Row key={item.id} item={item} onClick={handleClick} />);
}
```
```
// ❌ Before – recomputes on every render
function Summary({ orders }: { orders: Order[] }) {
  const total = orders.reduce((sum, o) => sum + o.amount, 0); // runs every render
  return <p>Total: {total}</p>;
}

// ✅ After – recomputes only when orders changes
function Summary({ orders }: { orders: Order[] }) {
  const total = useMemo(() => orders.reduce((sum, o) => sum + o.amount, 0), [orders]);
  return <p>Total: {total}</p>;
}
```

## Jebakan

- Avoid derived work in render: precompute, or compute inside memoized helpers.
- Control list size: window/virtualize long lists; avoid rendering hidden items.
- Keys: ensure stable keys; avoid index when order can change.
- Effects: verify dependency arrays; avoid effects that re-run on every render.

## Guardrail

- Jangan menerapkan lebih dari satu optimasi sebelum mengukur ulang; efeknya tidak bisa diatribusikan.
- Jangan menambah `memo` bila props tidak stabil — hasilnya nol dan menambah kompleksitas.
- Jangan mengubah perilaku/key/dependency hanya untuk "mengurangi render".
- Jangan mengklaim perbaikan tanpa baseline dan angka sesudah.

## Kriteria selesai

- [ ] Baseline render (jumlah/durasi) tercatat.
- [ ] Optimasi diterapkan satu per satu dan diukur ulang.
- [ ] Perbaikan terlihat di Profiler (Ranked/Flamegraph), bukan hanya feel.
- [ ] List panjang: row memo + virtualisasi bila perlu.
- [ ] Perilaku UI dan dependency effect tetap benar.

## Rujukan

- references/asli.md
- references/examples.md

## Sumber

- `https://react.dev/reference/react/memo` — kapan `memo` berguna dan syarat props stabil.
- `https://react.dev/reference/react/useMemo` — memoize nilai mahal dan dependency-nya.
- `https://react.dev/learn/react-developer-tools` — React DevTools dan Profiler.
- `https://react.dev/reference/react/Profiler` — komponen `Profiler` untuk pengukuran programatik.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
