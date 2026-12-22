# Lab api-spec-klien (port 8893)

Stub lokal meniru kontrak `POST /communication-preferences/v3/subscribe`: 200 bila `emailAddress` dan
`subscriptionId` ada, 422 bila kurang, 400 bila body bukan JSON, 404 untuk path lain.
Tidak ada kunci, tidak ada panggilan ke `api.hubapi.com`.

## Bangun

```bash
L=~/.hermes/labs/api-spec-klien; mkdir -p $L; cd $L
cp <skill>/scripts/spec_client.py <skill>/scripts/server_lab.py <skill>/scripts/selftest.sh .
cp <skill>/references/spec-hubspot-comms-v3.json spec-hubspot.json
python3 -m pip install "jsonschema==4.26.0" "openapi-spec-validator==0.7.1"
ss -ltn | grep 8893 || echo "port bebas"
```

## Jalankan

```bash
python3 server_lab.py > server.log 2>&1 &     # latar; log: "lab siap di http://127.0.0.1:8893"
bash selftest.sh                               # seluruh rantai + kontrol negatif
```

Atau manual berurutan (lihat `## Prosedur` di SKILL.md): `parse`, `build`, `validate`, `send`.

## Bukti yang diharapkan

- `curl -s -o /dev/null -w '%{http_code}\n' -X POST http://127.0.0.1:8893/communication-preferences/v3/subscribe -H 'Content-Type: application/json' -d '{}'` → `422`
- `curl -s -X POST ... -d '{"emailAddress":"a@b.c","subscriptionId":"1"}'` → `200` + `"ok": true`
- `bash selftest.sh` → baris akhir `HASIL: LULUS`

## Bersihkan

```bash
fuser -k 8893/tcp 2>/dev/null; rm -f req.json req-salah.json req-get.json server.log
```

Port sengaja tetap 8893 (di luar 8888/8890 yang sering terpakai). Bila bentrok, `PORT=8894 bash selftest.sh`
dan sesuaikan `--base`.
