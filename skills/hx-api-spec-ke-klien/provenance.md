# Provenance

| Spec | URL asli | Diambil dari | SHA256 | Lisensi |
|---|---|---|---|---|
| spec-hubspot-comms-v3.json | https://api.hubapi.com/communication-preferences/v3 (x-origin `https://api.hubapi.com/api-catalog-public/v1/apis/communication-preferences/v3`) | https://api.apis.guru/v2/specs/hubapi.com/communication-preferences/v3/openapi.json | `9788db4a1ccd0384fbe9fab490ea4008ac067c68015315e7ce401aac65f162b8` | MIT (kemasan apis.guru; isi spec milik HubSpot) |
| spec-easypdf-make-pdf.json | https://www.easypdfserver.com/openapi.yaml | https://api.apis.guru/v2/specs/easypdfserver.com/1/openapi.json | `161ee791f6a0885195e4b801a0130ed21db48fb7e4504f394074c13e6d6e0368` | MIT (kemasan apis.guru) |
| spec-playablelocations-v3.json | https://playablelocations.googleapis.com/$discovery/rest?version=v3 | https://api.apis.guru/v2/specs/googleapis.com/playablelocations/v3/openapi.json | `d4dd49d1791f721fc34aaa02702c8a613ffcfc82ac2237b1f8ccc12dcf96192e` | MIT (kemasan apis.guru) |

Katalog: https://api.apis.guru/v2/list.json (diunduh 2026-12-19, 8.855.894 byte).
Alat: `jsonschema==4.26.0`, `openapi-spec-validator==0.7.1`, Python 3.14.9.

## Yang diubah

- Spec disimpan **utuh** apa adanya; tidak ada field dihapus/ditambah. Hanya nama berkas diganti.
- `spec_client.py`, `server_lab.py`, `selftest.sh` ditulis baru untuk skill ini (MIT).
- Lab meniru kontrak HubSpot hanya untuk 2 operasi (`subscribe` 200/422, `status/email` 200); sisanya
  tidak disimulasikan.
- Tidak ada kunci API di dalam berkas; `hapikey`/Bearer hanya disebut sebagai prasyarat manual.

## Batas

Bukti hanya menyatakan request **sesuai skema** dan diterima stub. Kecocokan perilaku server asli
(otentikasi, kuota, semantik bisnis) tidak diuji dan tidak diklaim.
