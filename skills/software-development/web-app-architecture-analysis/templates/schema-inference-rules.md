# Schema Inference Rules: JS Patterns → SQL DDL

## Column Type Inference

| JS Pattern | PostgreSQL Type | Notes |
|------------|-----------------|-------|
| `id`, `uuid` (generated) | `uuid PRIMARY KEY DEFAULT gen_random_uuid()` | Supabase default |
| `created_at`, `updated_at`, `tanggal_*` | `timestamptz DEFAULT now()` | Auto-set via trigger or default |
| `nominal`, `harga`, `jumlah`, `total` | `numeric(15,2)` or `bigint` (cents) | Indonesian currency: use `numeric` |
| `status`, `role`, `jenis`, `tipe` | `text CHECK (val IN (...))` | Enum via CHECK constraint |
| `nik`, `no_ktp`, `no_kk` | `text UNIQUE` | 16-digit, leading zeros matter |
| `hp`, `telepon`, `wa` | `text` | Store as `628xxxx` format |
| `email` | `text UNIQUE` | Lowercase normalized |
| `alamat`, `keterangan`, `catatan` | `text` | Long text OK |
| `foto_url`, `ttd_url`, `bukti_url` | `text` | Supabase Storage public URL |
| `is_active`, `is_verified`, `deleted` | `boolean DEFAULT false` | |
| `lat`, `lng`, `latitude`, `longitude` | `numeric(10,8)` | GPS precision |
| `sort_order`, `urutan` | `integer DEFAULT 0` | |
| `metadata`, `extra`, `payload` | `jsonb` | Flexible structured data |

## Relationship Inference

| JS Pattern | Relationship | SQL |
|------------|--------------|-----|
| `.eq('user_id', uid)` | FK to `auth.users` | `user_id uuid REFERENCES auth.users(id)` |
| `.eq('nik', nik)` | FK to `warga` | `nik text REFERENCES warga(nik)` |
| `.select('*, profile:profiles(*)')` | FK to `profiles` | `profile_id uuid REFERENCES profiles(id)` |
| `storage.from('avatars')` | Storage bucket | `INSERT INTO storage.buckets (id, name, public) VALUES ('avatars', 'avatars', true)` |

## RLS Policy Templates

```sql
-- Owner-only (warga sees own data by nik)
CREATE POLICY "warga_own" ON warga
  FOR ALL USING (nik = (auth.jwt() ->> 'user_metadata' ->> 'nik'));

-- RT role sees all
CREATE POLICY "rt_all" ON warga
  FOR ALL USING ((auth.jwt() ->> 'user_metadata' ->> 'role') = 'RT');

-- Public read, auth write
CREATE POLICY "public_read" ON pengaturan_rt
  FOR SELECT USING (true);
CREATE POLICY "rt_write" ON pengaturan_rt
  FOR INSERT, UPDATE, DELETE USING ((auth.jwt() ->> 'user_metadata' ->> 'role') = 'RT');

-- Enable RLS
ALTER TABLE warga ENABLE ROW LEVEL SECURITY;
ALTER TABLE iuran ENABLE ROW LEVEL SECURITY;
-- ... all tables
```

## Index Recommendations

| Column | Index Type | Reason |
|--------|------------|--------|
| `nik` (warga) | `UNIQUE` | PK alternative, lookup |
| `user_id` (all) | `INDEX` | FK joins, RLS filters |
| `status` (iuran, surat, pengaduan) | `INDEX` | Filter by status |
| `tanggal_*`, `created_at` | `INDEX` | Time-range queries |
| `rt, rw` (warga) | `INDEX` | Geographic filtering |

## Migration Order

1. **Extensions**: `uuid-ossp`, `pgcrypto`, `pg_stat_statements`
2. **Custom types**: ENUMs for status/role
3. **Tables**: Parent first (warga), then children (iuran, surat, etc.)
4. **Indexes**: After data load for bulk insert perf
5. **RLS**: Enable + policies
6. **Triggers**: `updated_at` auto-update
7. **Storage buckets**: Via Supabase dashboard or SQL
8. **Realtime**: `ALTER PUBLICATION supabase_realtime ADD TABLE ...`
9. **Edge Functions**: Deploy via CLI