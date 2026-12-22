# Supabase Client Patterns & Schema Inference Rules

## Client Initialization Patterns

```javascript
// Standard (CDN/ESM)
import { createClient } from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm'
const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY)

// With options
const supabase = createClient(url, key, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
  db: { schema: 'public' },
  global: { headers: { 'X-Custom-Header': 'value' } }
})
```

## Auth Patterns

| Pattern | Code | Inference |
|---------|------|-----------|
| Email/password sign in | `supabase.auth.signInWithPassword({email, password})` | `auth.users` table, email confirmed |
| Magic link | `supabase.auth.signInWithOtp({email})` | Email provider enabled |
| OAuth | `supabase.auth.signInWithOAuth({provider: 'google'})` | OAuth providers configured |
| Session restore | `supabase.auth.getSession()` + `onAuthStateChange` | JWT in localStorage (`sb-<ref>-auth-token`) |
| User metadata | `user.user_metadata` / `user.app_metadata` | Custom claims, roles in JWT |
| RLS context | `supabase.rpc('get_user_role')` | Postgres function for role check |

## Database Query Patterns → Schema Inference

### Select
```javascript
// Basic
supabase.from('table').select('col1, col2, col3')
// → columns: col1, col2, col3 exist

// With relations (foreign keys)
supabase.from('orders').select('*, customer:customers(name, email)')
// → orders has FK to customers, customers has name, email

// Count
supabase.from('table').select('*', { count: 'exact', head: true })
// → table exists, RLS may filter rows

// Range (pagination)
supabase.from('table').select('*').range(0, 24)
// → pagination support
```

### Insert
```javascript
supabase.from('table').insert({ col1: 'val', col2: 123 })
// → columns col1 (text), col2 (int), auto UUID id, created_at timestamp
```

### Update
```javascript
supabase.from('table').update({ status: 'done' }).eq('id', uuid)
// → status column, id is PK (uuid)
```

### Upsert
```javascript
supabase.from('table').upsert({ id: uuid, data: 'x' }, { onConflict: 'id' })
// → id is unique/PK
```

### RLS Indicators
```javascript
// Select specific columns (not *) = likely RLS policy restricting columns
supabase.from('profiles').select('id, username, avatar_url')

// Filter by auth.uid() = RLS policy using auth.uid()
supabase.from('posts').select('*').eq('user_id', supabase.auth.getUser().id)

// Service role key usage = admin bypass
supabaseAdmin.from('table').select('*') // different client with service_role key
```

## Storage Patterns

```javascript
// Upload
supabase.storage.from('bucket-name').upload('path/file.png', file)
// → bucket 'bucket-name' exists, path structure

// Public URL
supabase.storage.from('bucket').getPublicUrl('path/file.png')
// → bucket is public or signed URLs used

// Signed URL (private bucket)
supabase.storage.from('bucket').createSignedUrl('path/file.png', 60)
// → private bucket, 60s expiry
```

## Realtime Patterns

```javascript
supabase.channel('channel-name')
  .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'messages' }, callback)
  .subscribe()
// → table 'messages' has realtime enabled in publication
```

## Edge Function Patterns

```javascript
supabase.functions.invoke('function-name', { body: { key: 'val' } })
// → Edge Function deployed, accepts JSON body
```

## Schema Inference Rules (JS → SQL)

| JS Pattern | SQL DDL Inference |
|------------|-------------------|
| `.from('users').select('id, email, created_at')` | `CREATE TABLE users (id uuid PK, email text UNIQUE, created_at timestamptz DEFAULT now())` |
| `.eq('user_id', uid)` | `user_id uuid REFERENCES auth.users(id)` |
| `.insert({ name, email, role })` | `name text, email text, role text CHECK (role IN (...))` |
| `.select('*, profile:profiles(*)')` | `FK to profiles table` |
| `storage.from('avatars')` | `storage.buckets INSERT ('avatars', public=true)` |
| `auth.uid()` in filter | `RLS policy: USING (auth.uid() = user_id)` |
| `onAuthStateChange` listener | `auth.users` table with triggers |

## Common Table Patterns (Indonesian RT/RW Apps)

| Table | Likely Columns | RLS Policy |
|-------|---------------|------------|
| `warga` | id, nik, nama, rt, rw, alamat, hp, foto_url, ttd_url, role, created_at | `role = 'RT'` sees all; `role = 'Warga'` sees own (nik = auth.uid()) |
| `iuran` | id, nik, nama, bulan, tahun, nominal, status, bukti_transfer, tgl_bayar | RT: all; Warga: own nik |
| `keuangan` | id, tanggal, keterangan, pemasukan, pengeluaran, foto_bukti | RT: all; Warga: read only |
| `surat_pengantar` | id, nik, nama_warga, jenis_surat, keterangan, status, ttd_pemohon, tgl_pengajuan | RT: all; Warga: own nik |
| `pengaduan` | id, nik, nama, jenis_aduan, isi, foto_bukti, status, tgl_pengaduan | RT: all; Warga: own nik |
| `pengaturan_rt` | key, value (JSON/text) | RT: write; All: read |

## Anti-Patterns to Flag

- **Hardcoded anon key in client** — OK (designed for public), but rotate periodically
- **Service role key in frontend** — CRITICAL: never expose service_role
- **No RLS on sensitive tables** — HIGH: data leak risk
- **`select('*')` on large tables** — PERF: over-fetching
- **Direct storage bucket public access for PII** — MEDIUM: use signed URLs
- **No `onAuthStateChange` cleanup** — LEAK: memory/subscription leaks