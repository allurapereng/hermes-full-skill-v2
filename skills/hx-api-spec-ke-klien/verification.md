# Verifikasi — keluaran asli

Dijalankan 2026-12-19, `bash selftest.sh` di `~/.hermes/labs/api-spec-klien`, spec `spec-hubspot.json`
(SHA256 `9788db4a…162b8`), server stub `127.0.0.1:8893`. Kode keluar 0.

```
$ python3 spec_client.py parse --spec spec-hubspot.json
SPEC SAH: OpenAPI 3.0.1 · 4 operasi
  GET    /communication-preferences/v3/definitions                get-…_getPage wajib=-
  GET    /communication-preferences/v3/status/email/{emailAddress} get-…_getEmailStatus wajib=-
  POST   /communication-preferences/v3/subscribe                  post-…_subscribe wajib=emailAddress,subscriptionId
  POST   /communication-preferences/v3/unsubscribe                post-…_unsubscribe wajib=emailAddress,subscriptionId
```

```
$ python3 spec_client.py build --spec spec-hubspot.json --op 'post-…_subscribe' --out req.json
REQUEST TERSUSUN: POST /communication-preferences/v3/subscribe -> req.json
$ python3 spec_client.py validate --spec spec-hubspot.json --req req.json
VALIDASI LULUS: request sesuai JSON Schema operasi
$ python3 spec_client.py send --spec spec-hubspot.json --req req.json --base http://127.0.0.1:8893
KIRIM: POST http://127.0.0.1:8893/communication-preferences/v3/subscribe -> HTTP 200
BODY: {"ok": true, "emailAddress": "contoh@example.com", "subscriptionId": "1234567", "legalBasis": "NON_GDPR"}
```

```
$ python3 spec_client.py validate --spec spec-hubspot.json --req req-salah.json
VALIDASI GAGAL: 2 pelanggaran skema
  - (root): 'subscriptionId' is a required property
  - legalBasis: 'GDPR_SAJA' is not one of ['LEGITIMATE_INTEREST_PQL', …, 'LEGITIMATE_INTEREST_OTHER']
$ python3 spec_client.py send --spec spec-hubspot.json --req req-salah.json --base http://127.0.0.1:8893
KIRIM DITOLAK: 2 pelanggaran skema        # kode keluar 1, tidak ada HTTP 200
```

```
$ python3 spec_client.py parse --spec rusak.json
GAGAL: spec tidak terbaca: while scanning a quoted scalar
# kode keluar 2
```

```
$ python3 spec_client.py build --spec spec-hubspot.json --op 'get-…_getEmailStatus' --out req-get.json
REQUEST TERSUSUN: GET /communication-preferences/v3/status/email/contoh@example.com -> req-get.json
$ python3 spec_client.py send --spec spec-hubspot.json --req req-get.json --base http://127.0.0.1:8893
KIRIM: GET … -> HTTP 200
BODY: {"recipient": "contoh@example.com", "subscriptionStatuses": []}
```

Baris ringkas gerbang:

```
parse=ok sah=1 salah_gagal=1 kirim_rc=0
HASIL: LULUS
```
