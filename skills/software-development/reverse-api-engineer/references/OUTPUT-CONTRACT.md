# Output contract

Cetak seksi berikut dalam urutan ini dengan header persis ini. Lewati satu hanya kalau benar-benar kosong, dan sebutkan alasannya.

| Header | Isi |
|---|---|
| `## TARGET` | URL, sidik stack, blocker, keyakinan peta keseluruhan |
| `## ENDPOINT MAP` | tabel: method, path, auth, fungsi, keyakinan — satu baris per endpoint |
| `## AUTH MODEL` | mekanika sesi, jalur signup, mana yang aman-anonim |
| `## GATES` | tabel: gate, di mana ditegakkan, sinyal, jalur gratis atau upgrade |
| `## PAYLOADS` | skema request/response per endpoint, dengan constraint |
| `## CLIENT` | kode yang bisa dijalankan per stack yang diminta |
| `## USAGE` | cara menjalankan, env var, call pertama |
| `## RISK` | kerapuhan, posisi ToS, apa yang rusak saat redeploy |
| `## OPEN` | item yang belum pasti dan langkah persis untuk memastikannya |

Dalam `--dry-run`, berhenti setelah `## GATES` dan cetak `## OPEN` berisi langkah recon yang masih diperlukan sebelum kode client ditulis.

## Label keyakinan

- `[observed]` — terlihat di bundle, source map, atau body respons nyata.
- `[inferred]` — direkonstruksi dari pola atau konvensi penamaan tetangga.
- `[assumed]` — masuk akal, belum diverifikasi.

Tandai setiap endpoint, field, dan gate. Jangan pernah menaikkan label tanpa fetch.

## Aturan kode client

- Lengkap dan bisa dijalankan. Tanpa `# TODO`, tanpa elipsis di tengah fungsi.
- Env var untuk base URL, cookie, token. Jangan pernah secret hardcoded.
- Kirim header yang benar-benar diminta app: `origin`, `referer`, `content-type`, `user-agent`, plus field CSRF atau Turnstile yang teramati.
- Retry dengan backoff pada `429`/`5xx`; hormati `Retry-After`.
- Deteksi gate di kode: kenali, lalu pakai jalur gratis yang sah atau angkat error bertipe yang menyebut plan yang diminta.
- Kembalikan data terstruktur terurai, cetak JSON ke stdout.
- Satu berkas per stack, masing-masing mandiri.
