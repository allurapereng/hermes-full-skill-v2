# Procedure

## Procedure

Jalankan berurutan. `--dry-run` berhenti setelah fase 4 dan mencetak rencananya.

### 1. Baseline
Ambil target dengan `web_extract`. Catat apa halaman itu, sidik stack-nya, dan setiap URL script, chunk, dan manifest. Katakan apa adanya dan segera kalau menemui Cloudflare, Turnstile, hCaptcha, shell JS-only, atau dinding auth. `web_extract` tidak memberi status code atau header respons — semua hal level-header berstatus `[assumed]` sampai ada tool yang menampakkannya, dan labeli begitu.

### 2. Surface extraction
Tarik setiap bundle, chunk, dan source map. Pakai `scripts/recon.py` untuk bagian mekanisnya. Kumpulkan: literal path, call site `fetch(`/`axios`/`XMLHttpRequest`, base URL, nama operation GraphQL, konstanta string yang menempel ke endpoint, config inline, ID `data-*`, state JSON yang tertanam, action form, hidden field.

Kalau app-nya cuma pembungkus tipis di atas provider yang dikenal (Supabase, Firebase, Stripe, Algolia, Clerk, Auth0), sebut provider-nya dan utamakan API publik provider itu daripada rekonstruksi pembungkusnya.

Kalau tidak ada bundle yang bisa dibaca sama sekali, katakan itu dan pindah ke bentuk jaringan yang teramati, bukan menebak.

### 3. Auth and session
Tentukan bagaimana app mengenali pemanggil: cookie session, bearer di `localStorage`, header bertanda tangan, CSRF token, Turnstile nonce, atau anonim. Catat endpoint signup dan login serta jalur akun paling murah. Tandai endpoint mana yang aman-anonim.

### 4. Gates, quotas, billing
Temukan setiap mekanisme yang membatasi pemakaian: handler `402`/`429`, modal upgrade, konstanta plan (`plan`, `tier`, `isPro`, `isPaid`, `credits`, `quota`, `remaining`, `limit`, `trial`, `free_prompts`), penulisan counter ke `localStorage`/`sessionStorage`, bentuk redirect `signup=1&plan=...`. Klasifikasikan masing-masing:

- **client-enforced** — counter lokal, tombol tersembunyi, div dengan CSS gate.
- **server-enforced** — ledger per-akun yang nyata.

Sebut jalur termurah yang bekerja: pakai anonim, akun baru, reset counter, atau pakai provider lain. Lihat [references/GATE-PATTERNS.md](references/GATE-PATTERNS.md).

Jangan menembus gate berbayar demi isi berbayar; yang dilaporkan adalah KLASIFIKASI gate (client vs server) dan jalur gratis yang sah.

### 5. Payload reconstruction
Per endpoint dalam scope, catat method, path, query, field body wajib dan opsional, tipe, enum, constraint, satu bentuk sukses, satu bentuk error. Catat polling, SSE, atau websocket lanjutan dan ID yang menyambungkannya. Pakai `scripts/probe.py` supaya retry dan klasifikasi gate ditangani otomatis.

### 6. Emit
Hasilkan artefak persis menurut [references/OUTPUT-CONTRACT.md](references/OUTPUT-CONTRACT.md): `## TARGET`, `## ENDPOINT MAP`, `## AUTH MODEL`, `## GATES`, `## PAYLOADS`, `## CLIENT`, `## USAGE`, `## RISK`, `## OPEN`. Mulai client dari `assets/client-template.py`, pertahankan plumbing retry/backoff/gate-nya, ganti tabel `ENDPOINTS` dengan yang benar-benar dipetakan.

