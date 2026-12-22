# Verifikasi — keluaran asli (UTC 2026-12-19T22:56Z)

Lab: `~/.hermes/cache/scratch/audit-spec` (spec disalin dari `evidence/K-apisguru/specs`,
sha identik dengan `provenance.md`). Perintah apa adanya, keluaran dipotong `head -5` hanya
pada bagian yang panjang; angka `temuan:` tidak dipotong.

## 1. Spec nyata — semua kena, rc=1

```
$ python3 scripts/spec_audit.py --spec .../abstractapi-geolocation.json --maks 2
OPERASI: 1 · publik eksplisit: 0 · temuan: 4 (H=1 M=3 L=0)
[MEDIUM] SEC-OPS     GET /v1/ :: tanpa security global maupun per-operasi
[HIGH  ] SEC-QUERY   GET /v1/ :: parameter sensitif di query: api_key
```

```
$ python3 scripts/spec_audit.py --spec .../authentiq.json --maks 2
OPERASI: 14 · publik eksplisit: 0 · temuan: 21 (H=11 M=8 L=2)
[HIGH  ] SEC-OPS     POST /key :: tanpa security global maupun per-operasi
[HIGH  ] SEC-OPS     DELETE /key :: tanpa security global maupun per-operasi
```

```
$ python3 scripts/spec_audit.py --spec .../airflow.json --maks 2
OPERASI: 73 · publik eksplisit: 0 · temuan: 29 (H=1 M=2 L=26)
[MEDIUM] SEC-PUBLIK  #/security :: seluruh API dinyatakan publik (security: []); tidak ada autentikasi di kontrak
[LOW   ] VER-BOCOR   POST /connections/test description :: New in version 2.2.0
```

## 2. Kontrol negatif — spec bersih 0 temuan, rc=0

```
$ python3 scripts/spec_audit.py --spec references/bersih.json
RINGKAS: 0
PUTUSAN: BERSIH — 0 temuan
$ echo $?
0
```

## 3. Kontrol positif — spec bersih dirusak, 6 temuan, rc=1

```
$ bash scripts/selftest.sh
== KONTROL NEGATIF (spec bersih, harus 0 temuan)
PUTUSAN: BERSIH — 0 temuan
== KONTROL POSITIF (spec bersih dirusak, harus >=3 temuan)
PUTUSAN: TIDAK LOLOS — 6 temuan
...
RATE-HDR RATE-NO429 SEC-OPS SEC-PUBLIK SEC-QUERY VER-BOCOR
HASIL: LULUS
```

## 4. Spec cacat — rc=2, bukan crash

```
$ head -c 200 .../authentiq.json > /tmp/rusak.json && python3 scripts/spec_audit.py --spec /tmp/rusak.json
GAGAL: spec tidak terbaca (Unterminated string starting at: line 11 column 15 (char 190))
$ echo $?
2
```

## 5. Integritas sumber

```
$ cd evidence/K-apisguru/specs && sha256sum -c ../specs.sha256
abstractapi-geolocation.json: OK
authentiq.json: OK
airflow.json: OK
```

## 6. Determinisme

Perintah 1 diulang dua kali: `temuan: 4`, `21`, `29` tetap sama, urutan baris identik
(`SEC-OPS` sebelum `SEC-QUERY`, path terurut abjad).
