#!/usr/bin/env python3
"""
Extract Supabase Schema from JS Source
Heuristic schema extractor from JavaScript source code.
Usage: python scripts/extract-supabase-schema.py <source_dir> <output_sql>
"""

import re
import os
import sys
from pathlib import Path
from collections import defaultdict

PATTERNS = {
    'from_table': re.compile(r'\.from\([\'"]([^\'"]+)[\'"]\)'),
    'select_cols': re.compile(r'\.select\([\'"]([^\'"]+)[\'"]\)'),
    'insert_obj': re.compile(r'\.insert\(\s*(\{[\s\S]*?\})\s*\)'),
    'update_obj': re.compile(r'\.update\(\s*(\{[\s\S]*?\})\s*\)'),
    'eq_filter': re.compile(r'\.eq\([\'"]([^\'"]+)[\'"]'),
    'storage_bucket': re.compile(r'storage\.from\([\'"]([^\'"]+)[\'"]\)'),
    'realtime_table': re.compile(r"event:\s*['\"](INSERT|UPDATE|DELETE)['\"].*table:\s*['\"]([^\'"]+)['\"]"),
    'rpc_call': re.compile(r'\.rpc\([\'"]([^\'"]+)[\'"]\)'),
    'auth_uid': re.compile(r'auth\.uid\(\)'),
    'service_role': re.compile(r'service_role|supabaseAdmin|createClient\([^)]*service_role'),
}

TYPE_HINTS = {
    'id': 'uuid PRIMARY KEY DEFAULT gen_random_uuid()',
    'uuid': 'uuid',
    'created_at': 'timestamptz DEFAULT now()',
    'updated_at': 'timestamptz DEFAULT now()',
    'tanggal': 'timestamptz',
    'waktu': 'timestamptz',
    'nominal': 'numeric(15,2)',
    'harga': 'numeric(15,2)',
    'jumlah': 'numeric(15,2)',
    'total': 'numeric(15,2)',
    'status': 'text',
    'role': 'text',
    'jenis': 'text',
    'tipe': 'text',
    'nik': 'text UNIQUE',
    'no_ktp': 'text UNIQUE',
    'no_kk': 'text UNIQUE',
    'hp': 'text',
    'telepon': 'text',
    'wa': 'text',
    'email': 'text UNIQUE',
    'alamat': 'text',
    'keterangan': 'text',
    'catatan': 'text',
    'foto_url': 'text',
    'ttd_url': 'text',
    'bukti_url': 'text',
    'is_active': 'boolean DEFAULT false',
    'is_verified': 'boolean DEFAULT false',
    'deleted': 'boolean DEFAULT false',
    'lat': 'numeric(10,8)',
    'lng': 'numeric(10,8)',
    'latitude': 'numeric(10,8)',
    'longitude': 'numeric(10,8)',
    'sort_order': 'integer DEFAULT 0',
    'urutan': 'integer DEFAULT 0',
    'metadata': 'jsonb',
    'extra': 'jsonb',
    'payload': 'jsonb',
}

FK_HINTS = {
    'user_id': 'auth.users(id)',
    'nik': 'warga(nik)',
    'profile_id': 'profiles(id)',
    'customer_id': 'customers(id)',
    'order_id': 'orders(id)',
}

def infer_type(col_name):
    col_lower = col_name.lower()
    for hint, sql_type in TYPE_HINTS.items():
        if hint in col_lower:
            return sql_type
    return 'text'

def infer_fk(col_name):
    col_lower = col_name.lower()
    for hint, ref in FK_HINTS.items():
        if hint in col_lower:
            return f'REFERENCES {ref}'
    return ''

def parse_js_file(filepath):
    content = Path(filepath).read_text(encoding='utf-8', errors='ignore')
    results = {
        'tables': defaultdict(set),
        'columns': defaultdict(set),
        'storage_buckets': set(),
        'realtime_tables': set(),
        'rpc_functions': set(),
        'uses_service_role': False,
        'uses_auth_uid': False,
    }

    # Find table names
    for match in PATTERNS['from_table'].finditer(content):
        results['tables'][match.group(1)].add(filepath)

    # Find selected columns
    for match in PATTERNS['select_cols'].finditer(content):
        cols = match.group(1)
        # Could be '*' or 'col1, col2, relation:table(col3, col4)'
        # Simple parsing: split by comma, ignore nested
        for col in cols.split(','):
            col = col.strip()
            if ':' in col:
                # relation:table(cols) - extract table
                parts = col.split(':')
                if len(parts) >= 2:
                    table_part = parts[1].split('(')[0].strip()
                    results['tables'][table_part].add(filepath)
            elif col != '*':
                results['columns'][col].add(filepath)

    # Find insert/update columns
    for pattern in [PATTERNS['insert_obj'], PATTERNS['update_obj']]:
        for match in pattern.finditer(content):
            obj_str = match.group(1)
            # Extract keys from { key: val, ... }
            keys = re.findall(r'([a-zA-Z_][a-zA-Z0-9_]*)\s*:', obj_str)
            for key in keys:
                results['columns'][key].add(filepath)

    # Find eq filters (potential FKs)
    for match in PATTERNS['eq_filter'].finditer(content):
        results['columns'][match.group(1)].add(filepath)

    # Storage buckets
    for match in PATTERNS['storage_bucket'].finditer(content):
        results['storage_buckets'].add(match.group(1))

    # Realtime
    for match in PATTERNS['realtime_table'].finditer(content):
        results['realtime_tables'].add(match.group(2))

    # RPC
    for match in PATTERNS['rpc_call'].finditer(content):
        results['rpc_functions'].add(match.group(1))

    # Service role
    if PATTERNS['service_role'].search(content):
        results['uses_service_role'] = True

    # Auth.uid()
    if PATTERNS['auth_uid'].search(content):
        results['uses_auth_uid'] = True

    return results

def merge_results(all_results):
    merged = {
        'tables': defaultdict(set),
        'columns': defaultdict(set),
        'storage_buckets': set(),
        'realtime_tables': set(),
        'rpc_functions': set(),
        'uses_service_role': False,
        'uses_auth_uid': False,
    }
    for r in all_results:
        for table, files in r['tables'].items():
            merged['tables'][table].update(files)
        for col, files in r['columns'].items():
            merged['columns'][col].update(files)
        merged['storage_buckets'].update(r['storage_buckets'])
        merged['realtime_tables'].update(r['realtime_tables'])
        merged['rpc_functions'].update(r['rpc_functions'])
        merged['uses_service_role'] |= r['uses_service_role']
        merged['uses_auth_uid'] |= r['uses_auth_uid']
    return merged

def generate_sql(merged):
    sql = []
    sql.append("-- ============================================================")
    sql.append("-- INFERRED SCHEMA FROM JAVASCRIPT SOURCE ANALYSIS")
    sql.append("-- ============================================================")
    sql.append("")
    sql.append("-- Extensions")
    sql.append('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')
    sql.append('CREATE EXTENSION IF NOT EXISTS "pgcrypto";')
    sql.append('CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";')
    sql.append("")

    # Group columns by table (heuristic: columns appearing with table in same file)
    table_columns = defaultdict(set)
    for col, files in merged['columns'].items():
        for table, t_files in merged['tables'].items():
            if files & t_files:
                table_columns[table].add(col)
                break
        else:
            # Column not tied to specific table - could be common (id, created_at)
            for table in merged['tables']:
                table_columns[table].add(col)

    # Ensure common columns
    for table in merged['tables']:
        for col in ['id', 'created_at', 'updated_at']:
            table_columns[table].add(col)

    # Generate CREATE TABLE
    for table in sorted(merged['tables'].keys()):
        cols = table_columns[table]
        sql.append(f"CREATE TABLE {table} (")
        col_defs = []
        for col in sorted(cols):
            col_type = infer_type(col)
            fk = infer_fk(col)
            constraints = []
            if 'PRIMARY KEY' in col_type:
                constraints.append('PRIMARY KEY')
            if 'UNIQUE' in col_type:
                constraints.append('UNIQUE')
            if fk:
                constraints.append(fk)
            col_def = f"    {col} {col_type}"
            if constraints:
                col_def += ' ' + ' '.join(constraints)
            col_defs.append(col_def)
        sql.append(',\n'.join(col_defs))
        sql.append(");")
        sql.append("")

    # RLS
    sql.append("-- Row Level Security")
    for table in sorted(merged['tables'].keys()):
        sql.append(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
    sql.append("")

    # Storage buckets
    if merged['storage_buckets']:
        sql.append("-- Storage Buckets")
        for bucket in sorted(merged['storage_buckets']):
            sql.append(f"INSERT INTO storage.buckets (id, name, public) VALUES ('{bucket}', '{bucket}', true) ON CONFLICT DO NOTHING;")
        sql.append("")

    # Realtime
    if merged['realtime_tables']:
        sql.append("-- Realtime Publications")
        for table in sorted(merged['realtime_tables']):
            sql.append(f"ALTER PUBLICATION supabase_realtime ADD TABLE {table};")
        sql.append("")

    # RPC Functions (stubs)
    if merged['rpc_functions']:
        sql.append("-- Edge Functions / RPC Stubs")
        for func in sorted(merged['rpc_functions']):
            sql.append(f"-- CREATE OR REPLACE FUNCTION {func}(...) RETURNS ... LANGUAGE plpgsql AS $$ BEGIN ... END; $$;")
        sql.append("")

    # Warnings
    if merged['uses_service_role']:
        sql.append("-- WARNING: Service role key detected in frontend code!")
        sql.append("-- NEVER expose service_role key in client-side code.")
        sql.append("")

    if merged['uses_auth_uid']:
        sql.append("-- INFO: auth.uid() usage detected - RLS policies likely use auth.uid()")

    return '\n'.join(sql)

def main():
    if len(sys.argv) < 3:
        print("Usage: python extract-supabase-schema.py <source_dir> <output_sql>")
        sys.exit(1)

    source_dir = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    js_files = list(source_dir.rglob('*.js')) + list(source_dir.rglob('*.ts')) + list(source_dir.rglob('*.jsx')) + list(source_dir.rglob('*.tsx'))
    print(f"Analyzing {len(js_files)} JS/TS files...")

    all_results = []
    for js_file in js_files:
        result = parse_js_file(js_file)
        if result['tables'] or result['columns']:
            all_results.append(result)

    merged = merge_results(all_results)
    sql = generate_sql(merged)

    output_file.write_text(sql)
    print(f"Schema written to {output_file}")

    # Summary
    print(f"\nSummary:")
    print(f"  Tables found: {len(merged['tables'])}")
    print(f"  Columns found: {len(merged['columns'])}")
    print(f"  Storage buckets: {len(merged['storage_buckets'])}")
    print(f"  Realtime tables: {len(merged['realtime_tables'])}")
    print(f"  RPC functions: {len(merged['rpc_functions'])}")
    print(f"  Service role detected: {merged['uses_service_role']}")
    print(f"  auth.uid() detected: {merged['uses_auth_uid']}")

if __name__ == '__main__':
    main()