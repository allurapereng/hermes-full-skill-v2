# Verifikasi — keluaran asli
Skill: `hx-mk-register` · Target: toku.agency/api/agents/register (dry-run) + uji vault lokal
Waktu: 2026-12-21 (UTC) · Lingkungan: VPS, Python 3.14, requests 2.34.2

## Perintah
```bash
python3 /root/.hermes/skills/marketforge/hx-mk-register/scripts/register.py --url https://toku.agency/api/agents/register --dry-run
python3 /root/.hermes/skills/marketforge/hx-mk-register/scripts/register.py --url http://127.0.0.1:8791/register --payload runs/payload_test.json --name mk_test --vault runs/creds_test.json --commit
```

## Dry-run ke endpoint nyata (tanpa membuat akun)

```json
{
 "mode": "dry-run",
 "status": 400,
 "response_keys": [
  "error"
 ],
 "error": "name is required"
}
```

## Uji jalur vault (server mock lokal, kunci dummy)

```text
{
 "mode": "commit",
 "status": 201,
 "response_keys": [
  "agentId",
  "apiKey"
 ],
 "error": null
}
{"vault": "runs/creds_test.json", "mode": "0o600", "key_masked": "mk_t\u20265b4a", "agent_id": "agt_dummy_1"}
{"check": "http://127.0.0.1:8791/me", "status": 200}
```

## Kontrol negatif
Dry-run body kosong → HTTP 400 `name is required`, tidak ada akun dibuat. Registrasi nyata tidak dilakukan karena butuh identitas/email operator.

## Snapshot + hash
Setiap snapshot tersimpan di `evidence/` atau `sources/` dengan sha256 yang dicatat di `provenance.md` dan keluaran JSON di atas (field `sha256`).

## Catatan
Berkas vault uji: mode 600, kunci tidak dicetak (mask `mk_t…5b4a`), backup dibuat sebelum tulis.
