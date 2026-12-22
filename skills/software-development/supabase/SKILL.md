---
name: supabase
description: "Build with Supabase, RLS, and CLI migrations."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [supabase, postgres, rls, auth, storage, cli]
triggers:
  - menyiapkan project Supabase, migrasi SQL, atau klien supabase-js
  - menulis/mengaudit RLS policy, storage policy, atau view dengan security_invoker
  - memakai Supabase CLI (init, migration new, db diff, db push, gen types) atau MCP server
dependencies:
  - Supabase CLI (v2.x) untuk workflow lokal/migrasi
  - Project Supabase + anon/service_role key, DATABASE_URL bila pakai psql
  - Docker untuk `supabase start` lokal
metadata:
  hermes:
    category: software-development
    tags: [supabase, postgres, rls, auth]
    related_skills: [postgres-readonly-queries, drizzle-migration-conflict]
---

# Supabase — CLI, migrasi, RLS, dan keamanan data

Dua hal yang sering menjatuhkan aplikasi Supabase: **RLS yang tidak lengkap** dan
**migrasi yang dikarang manual**. Selalu cek schema nyata sebelum menulis, dan
buat file migrasi lewat `supabase migration new <name>`.

## When to use

- Menyiapkan project Supabase lokal/remote, menulis migrasi, atau generate TypeScript types.
- Mendesain dan mengaudit RLS policy (SELECT/INSERT/UPDATE/DELETE), auth, dan storage policy.
- Memakai Supabase CLI atau MCP server (`search_docs`, `execute_sql`, `get_advisors`) untuk inspeksi.
- Mendiagnosis bug data: update mengembalikan 0 baris, upsert file gagal, atau query pakai service_role di klien.

**Bukan untuk:** Postgres umum tanpa Supabase (pakai skill postgres); Firebase/ORM lain;
menyimpan service_role key di bundle klien; migrasi yang belum diuji (selalu uji di lokal).

## Alur kerja

1. **Inspeksi dulu**: schema, migrasi terdahulu, RLS yang aktif, advisor yang ada.
2. **Workflow lokal**: `supabase init` → `supabase start` → tulis perubahan di lokal → `supabase db diff -f <nama>` atau `supabase migration new <nama>` lalu edit SQL.
3. **Uji**: `supabase db reset` untuk replay semua migrasi dari nol; `supabase db lint`.
4. **Review**: baca SQL dan rencana rollback/forward-fix sebelum deploy remote yang diotorisasi.
5. **Deploy remote**: `supabase link --project-ref <ref>` lalu `supabase db push` (setelah diotorisasi).
6. **Generate types**: `supabase gen types typescript --local > src/database.types.ts`.
7. **Advisors & test**: jalankan advisor dan test aplikasi; catat temuan.
8. **MCP** (bila tersedia): `search_docs` untuk dokumentasi; `execute_sql` untuk query baca; `get_advisors` bila CLI lama.

## Contoh SQL (pola yang benar)

```sql
-- RLS harus diaktifkan
alter table public.todo_lists enable row level security;

-- SELECT: wrap auth.uid() dengan (select ...) agar di-cache planner
create policy "select own lists" on public.todo_lists for select
  to authenticated
  using ( (select auth.uid()) = user_id );

-- INSERT: with check wajib
create policy "insert own lists" on public.todo_lists for insert
  to authenticated
  with check ( (select auth.uid()) = user_id );

-- UPDATE: butuh SELECT policy agar baris terlihat; with check mencegah pindah pemilik
create policy "update own lists" on public.todo_lists for update
  to authenticated
  using ( (select auth.uid()) = user_id )
  with check ( (select auth.uid()) = user_id );

-- DELETE
create policy "delete own lists" on public.todo_lists for delete
  to authenticated
  using ( (select auth.uid()) = user_id );
```

```sql
-- View: jangan bypass RLS. Security invoker membuat view mengikuti RLS pemanggil.
create or replace view public.my_todos
with (security_invoker = true)
as select * from public.todo_lists where (select auth.uid()) = user_id;

-- Fungsi privileged: set search_path agar tidak bisa di-hijack
create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$ select (auth.jwt() -> 'app_metadata' ->> 'role') = 'admin' $$;
```

```javascript
// Klien: hanya anon key di browser; service_role hanya di server.
import { createClient } from '@supabase/supabase-js'
const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
)
const { data, error } = await supabase.from('todo_lists').select('*')
if (error) throw error
```

## Perintah nyata

```bash
# Workflow lokal
supabase init
supabase start
supabase status                      # ambil URL/keys lokal
supabase migration new add_todos     # WAJIB: jangan mengarang nama file
supabase db reset                    # replay semua migrasi + seed
supabase db diff -f add_todos        # diff schema lokal -> file migrasi
supabase db lint                     # cek SQL/plpgsql

# Remote (butuh otorisasi)
supabase link --project-ref "$SUPABASE_PROJECT_REF"
supabase db push
supabase gen types typescript --local > src/database.types.ts

# Versi CLI — db query butuh v2.79.0+, db advisors butuh v2.81.3+
supabase --version
supabase db query "select now();" || psql "$DATABASE_URL" -c "select now();"
supabase db advisors --local || true
```

```bash
# Kalau CLI lama: query lewat psql
psql "$DATABASE_URL" -c "\d+ public.todo_lists"
psql "$DATABASE_URL" -c "select relname, relrowsecurity from pg_class where relname='todo_lists';"
```

```bash
# Storage: contoh policy bucket private
# bucket 'avatars' harus private; policy berbasis auth.uid()
```

## Keamanan yang wajib dicek

- **Auth & session**: `app_metadata`/`auth.jwt()` untuk otorisasi bisa **basi** sampai token user di-refresh — jangan andalkan untuk pencabutan akses instan.
- **API key & client exposure**: `service_role` melewati RLS; jangan pernah masuk bundle browser. `anon` aman hanya bila RLS aktif.
- **RLS, view, dan kode privileged**: view default `security definer` di Postgres (bypass RLS) → set `security_invoker=true`. Fungsi security definer wajib `set search_path`.
- **UPDATE butuh SELECT policy**: tanpa itu update mengembalikan 0 baris tanpa error.
- **Storage upsert butuh INSERT + SELECT + UPDATE**: hanya INSERT → upload baru jalan, replace gagal diam-diam.
- **Dependency/supply chain**: pin versi, audit paket, jangan pakai key di repo.
- **Jangan memakai `user_metadata` untuk otorisasi** — user bisa mengubahnya sendiri; gunakan `app_metadata`.

## Jebakan

- **Migrasi dikarang manual**: selalu `supabase migration new <name>`; jangan andalkan ingatan untuk format nama/ timestamp.
- **`supabase db reset` menghapus data lokal** — hanya untuk lingkungan dev.
- **Service role di frontend** = RLS tidak berarti; cek env yang masuk ke build.
- **Policy `for all` tanpa `with check`** membolehkan baris baru dengan `user_id` milik orang lain.
- **`auth.role() = 'authenticated'`** deprecated; gunakan `to authenticated` atau `(select auth.role())`.
- **RLS aktif tapi tanpa policy** = semua query ditolak (tampak seperti data kosong) — bedakan dengan error.
- **Realtime**: RLS tetap berlaku untuk subscription; pastikan policy SELECT ada.
- **`db push` ke production** harus diotorisasi terpisah; uji `db reset` + advisor dulu.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- **Versi CLI**: `db query`/`db advisors` bisa tidak ada di versi lama — lihat fallback di atas.

## Verifikasi

- `supabase db reset` sukses dari nol (migrasi replay bersih).
- Sebagai user A: SELECT hanya baris miliknya; UPDATE baris user B → 0 baris/denied; INSERT dengan `user_id` lain ditolak.
- Sebagai anon: semua tabel ber-RLS mengembalikan kosong/error, bukan data.
- Storage: upload, replace (upsert), dan delete diuji dengan policy yang sama.
- `supabase gen types` menghasilkan tipe tanpa error; advisor dijalankan dan temuannya dicatat.

## Sumber

- https://supabase.com/docs
- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://supabase.com/docs/reference/cli/introduction
- https://supabase.com/docs/guides/local-development

## Referensi lokal

- `references/asli.md`, `references/skill-feedback.md`
- `CHANGELOG.md` di root skill
