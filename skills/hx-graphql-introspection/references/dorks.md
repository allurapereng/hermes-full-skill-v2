# dorks.md — pencarian endpoint GraphQL (≤25 baris)

`$D` = domain target. Kolom terakhir = cara verifikasi, bukan klaim.

| dork (pasif) | sinyal | verifikasi |
|---|---|---|
| `site:$D inurl:graphql` | jalur kandidat di indeks | buka, cek JSON bukan HTML |
| `site:$D "__schema"` | respons introspection terindeks | cocokkan dengan POST langsung |
| `site:$D "IntrospectionQuery"` | klien GraphQL (Apollo/Relay) di bundle | ambil URL endpoint dari bundle |
| `site:$D inurl:graphiql OR inurl:playground OR inurl:altair` | IDE GraphQL terbuka | kirim `{__typename}` |
| `site:$D ext:graphql OR ext:gql` | berkas skema/fragmen di repo publik | field di dalamnya jadi kandidat uji |
| `site:$D "Unknown argument" OR "Cannot query field"` | pesan galat GraphQL bocor | catat nama tipe dari pesan |

| probe aktif | sinyal positif | catatan false positive |
|---|---|---|
| `POST /graphql {"query":"{__typename}"}` | `{"data":{"__typename":"Query"}}` | SPA balas HTML 200 → bukan endpoint |
| `GET /graphql` | `Allow: POST` / 400 JSON | 200 HTML = fallback router |
| `POST /api/graphql`, `/v1/graphql`, `/query` | JSON `errors`/`data` | 500 HTML = rute tidak ada |
| `POST /graphql {"query":"{__schema{types{name}}}"}` | daftar tipe | balasan `introspection disabled` tetap temuan |

Urutan: dork pasif → probe `__typename` → baru introspection penuh.
