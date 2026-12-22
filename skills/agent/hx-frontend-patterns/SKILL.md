---
name: frontend-patterns
description: 'Use when designing React components and custom hooks.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# frontend-patterns

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/frontend-patterns/SKILL.md` (sumber asli).

# Frontend Development Patterns

Modern frontend patterns for React, Next.js, and performant user interfaces.

## When to Activate

- Building React components (composition, props, rendering)
- Managing state (useState, useReducer, Zustand, Context)
- Implementing data fetching (SWR, React Query, server components)
- Optimizing performance (memoization, virtualization, code splitting)
- Working with forms (validation, controlled inputs, Zod schemas)
- Handling client-side routing and navigation
- Building accessible, responsive UI patterns

## Privacy and Data Boundaries

Frontend examples should use synthetic or domain-generic data. Do not collect, log, persist, or display credentials, access tokens, SSNs, health data, payment details, private emails, phone numbers, or other sensitive personal data unless the user explicitly requests a scoped implementation with appropriate validation, redaction, and access controls.

Avoid adding analytics, tracking pixels, third-party scripts, or external data sinks without explicit approval. When handling user data, prefer least-privilege APIs, client-side redaction before logging, and server-side validation for every boundary.

## Component Patterns

### Composition Over Inheritance

```typescript
// PASS: GOOD: Component composition
interface CardProps {
  children: React.ReactNode
  variant?: 'default' | 'outlined'
}

export function Card({ children, variant = 'default' }: CardProps) {
  return <div className={`card card-${variant}`}>{children}</div>
}

export function CardHeader({ children }: { children: React.ReactNode }) {
  return <div className="card-header">{children}</div>
}

export function CardBody({ children }: { children: React.ReactNode }) {
  return <div className="card-body">{children}</div>
}

// Usage
<Card>
  <CardHeader>Title</CardHeader>
  <CardBody>Content</CardBody>
</Card>
```

### Compound Components

```typescript
interface TabsContextValue {
  activeTab: string
  setActiveTab: (tab: string) => void
}

const TabsContext = createContext<TabsContextValue | undefined>(undefined)

export function Tabs({ children, defaultTab }: {
  children: React.ReactNode
  defaultTab: string
}) {
  const [activeTab, setActiveTab] = useState(defaultTab)

  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab }}>
      {children}
    </TabsContext.Provider>
  )
}

export function TabList({ children }: { children: React.ReactNode }) {
  return <div className="tab-list">{children}</div>
}

export function Tab({ id, children }: { id: string, children: React.ReactNode }) {
  const context = useContext(TabsContext)
  if (!context) throw new Error('Tab must be used within Tabs')

  return (
    <button
      className={context.activeTab === id ? 'active' : ''}
      onClick={() => context.setActiveTab(id)}
    >
      {children}
    </button>
  )
}

// Usage
<Tabs defaultTab="overview">
  <TabList>
    <Tab id="overview">Overview</Tab>
    <Tab id="details">Details</Tab>
  </TabList>
</Tabs>
```

### Render Props Pattern

```typescript
interface DataLoaderProps<T> {
  url: string
  children: (data: T | null, loading: boolean, error: Error | null) => React.ReactNode
}

export function DataLoader<T>({ url, children }: DataLoaderProps<T>) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)

  useEffect(() => {
    fetch(url)
      .then(res => res.json())
      .then(setData)
      .catch(setError)
      .finally(() => setLoading(false))
  }, [url])

  return <>{children(data, loading, error)}</>
}

// Usage
<DataLoader<Market[]> url="/api/markets">
  {(markets, loading, error) => {
    if (loading) return <Spinner />
    if (error) return <Error error={error} />
    return <MarketList markets={markets!} />
  }}
</DataLoader>
```

## Custom Hooks Patterns

### State Management Hook

```typescript
export function useToggle(initialValue = false): [boolean, () => void] {
  const [value, setValue] = useState(initialValue)

  const toggle = useCallback(() => {
    setValue(v => !v)
  }, [])

  return [value, toggle]
}

// Usage
const [isOpen, toggleOpen] = useToggle()
```

### Async Data Fetching Hook

```typescript
interface UseQueryOptions<T> {
  onSuccess?: (data: T) => void
  onError?: (error: Error) => void
}

export function useQuery<T>(url: string, options: UseQueryOptions<T> = {}) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<Error | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    fetch(url, { signal: controller.signal })
      .then(r => r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`)))
      .then((json: T) => { setData(json); setError(null); options.onSuccess?.(json) })
      .catch((e: Error) => { if (e.name !== 'AbortError') { setError(e); options.onError?.(e) } })
      .finally(() => setLoading(false))
    return () => controller.abort()
  }, [url])

  return { data, error, loading }
}
```

## When to Use — kapan dipakai

- Merancang komponen React yang bisa dipakai ulang: komposisi, compound component, render props.
- Butuh custom hook untuk state atau async fetching lengkap dengan AbortController dan cleanup.
- Review batas privasi data di komponen: jangan bocorkan PII ke log atau analytics props.
- Bukan untuk: routing/bundling Next.js (`nextjs-turbopack`), pemilihan gaya visual (`ui-ux-pro-max`), audit aksesibilitas (`hx-web-audit-aksesibilitas`), atau token desain (`design-md`).

## Alur kerja

1. Baca stack nyata dulu: `npm ls react react-dom` dan cari pola yang sudah ada di `src/`.
2. Pilih pola paling sederhana yang menutupi kebutuhan; jangan naik ke abstraksi sampai ada 2+ pemakai nyata.
3. Compound component: ekspos subkomponen + Context internal. Render prop: teruskan data yang sudah dihitung, bukan setter mentah.
4. Hook: satu tanggung jawab, nama `use*`, fetch dengan `AbortController` + cleanup; jangan panggil hook secara kondisional.
5. Tambah test perilaku (loading/error/abort), lalu jalankan typecheck, lint, dan test.

## Perintah

```bash
npm ls react react-dom
npx tsc --noEmit
npx eslint "src/**/*.{ts,tsx}"
npx vitest run --coverage
rg -n "useEffect|useMemo|useCallback" src | wc -l
```

## Jebakan

- Abstraksi prematur: satu pemakai tidak butuh generic hook; duplikasi kecil lebih murah daripada API yang salah.
- Memanggil hook di dalam if/loop melanggar rules of hooks; pindahkan ke level teratas komponen.
- Stale closure: dependency `useEffect` tidak lengkap membuat data basi; jangan menambal dengan `// eslint-disable`.
- Derived state lewat `useEffect` + `useState` menambah render ganda; hitung saat render.
- Context global yang sering berubah me-render semua konsumen; pecah context atau stabilkan nilai dengan `useMemo`.
- `key={index}` rusak saat list berubah urutan/dihapus; pakai id stabil.
- Jangan kirim objek user utuh ke analytics/log; pilih field minimum yang aman.

## Verifikasi

- `npx tsc --noEmit` dan `npx eslint` bersih 2× berturut-turut.
- Satu kasus salah (prop wajib dihilangkan) harus gagal typecheck; test loading/error/abort harus lulus.
- Pastikan abort tidak memanggil setState setelah unmount (test unmount).

## Sumber

- https://react.dev/learn/reusing-logic-with-custom-hooks
- https://react.dev/reference/rules/rules-of-hooks
- https://react.dev/learn/passing-data-deeply-with-context
- https://github.com/affaan-m/ECC
