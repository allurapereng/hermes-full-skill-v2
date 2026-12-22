# Provenance

| Item | Nilai |
|---|---|
| Sumber | Exploit-DB 52699 — `Keycloak 26.7.2 - Unauthenticated Account Takeover` |
| URL | https://www.exploit-db.com/exploits/52699 |
| Raw | https://www.exploit-db.com/raw/52699 (diunduh 2026-12-19) |
| SHA-256 berkas mentah | `4539e869acf8d75c...` (52699.py, 43.286 byte, 1.021 baris) |
| Penulis | Abel Maldonado (Orevim) |
| Tanggal terbit | 2026-10-21 |
| CVE / CWE | CVE-2026-18963 / CWE-640 — GHSA-4gv3-mc9p-5wqc |
| Repo PoC | https://github.com/orevim/CVE-2026-18963-PoC |
| Lisensi | MIT (LICENSE repo, © 2026 Abel Maldonado Requena); EDB menandai GPLv2 per entri — MIT dipakai karena kode diambil dari repo |
| Kandidat lain | EDB 52705 (Ruflo MCP Bridge, unauth RCE) — tidak dipakai |

## Yang diubah

- `scripts/chain.py` ditulis ulang ringkas dari PoC 1.021 baris: tanpa Playwright, tanpa pacer,
  tanpa capture per-request. Alur 6 langkah dipertahankan.
- **Perbaikan perilaku**: langkah username hanya mengirim `username`, tidak lagi membawa
  `authenticationExecution` milik layar selector. Di 26.6.2 versi PoC asli berhenti dengan
  `username_missing`; setelah diperbaiki rantai sampai ke halaman Update password.
- Redirect tidak diikuti (handler redirect) supaya `Location`/status tiap langkah terbaca.
- Ditambah langkah 9 (login password lama) sebagai kontrol negatif, dan `--token-client`
  terpisah karena `account-console` tidak punya direct access grant.
- Lab dibuat https self-signed (cookie `Secure`), `verifyEmail=true`, SMTP sink lokal.
- Lisensi turun dari GPLv2 ke MIT mengikuti repo; atribusi penulis dipertahankan di sini.
