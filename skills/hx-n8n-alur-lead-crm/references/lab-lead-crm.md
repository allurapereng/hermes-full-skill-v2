# Lab: sumber lead tiruan + CRM tiruan

Semua di `~/.hermes/labs/n8n-lead-crm/`. Tanpa kunci API, tanpa internet.

## mock_source.py (8841)
Meniru hasil scrape peta: `GET /places?q=<kota|nama>` → `{"total":n,"items":[{name,phone,city,site}]}`.
4 baris contoh (Bandung/Cimahi). `q` kosong = semua; `q` tak cocok = `{"total":0,"items":[]}`.

## crm.py (8842)
CRM minimal ke sqlite:
- `POST /leads` body `{name,phone,city,source}` → 201; telepon duplikat → 200 `{"duplikat":true}`; tanpa phone → 422.
- `GET /leads` → `{count, leads:[...]}` untuk bukti.
- Tabel dibuat otomatis; hapus `crm.sqlite` untuk mulai dari nol.

## Kontrak node (wf.json)
| Node | Peran | Catatan |
|---|---|---|
| Jalan manual | manualTrigger | pemicu CLI |
| Ambil lead (sumber) | httpRequest GET | URL ber-`=` + `$env.LEAD_Q` |
| Pecah item | code | `items` → item per lead, lempar error bila kosong |
| Normalisasi field | set | name/phone/city/source, nilai ber-`=` |
| Kirim ke CRM | httpRequest POST | `jsonBody: ={{ JSON.stringify($json) }}`, `batchSize 2` |

Ganti `mock_source.py` dengan Apify/SerpAPI dan `crm.py` dengan HubSpot/Airtable dengan mempertahankan
dua kontrak di atas (field + status), maka sisa alur tidak perlu diubah.

## Bukti siap pakai
`crm.sqlite` + keluaran `GET /leads` adalah bukti; log n8n saja tidak cukup karena node terakhir bisa
tidak tereksekusi saat item kosong.
