# Alur pakai skill

## Alur pakai skill

1. **Jalanin `workflow.md`** — pipeline 6 fase: Triase → Verifikasi/PoC → Impact → Cari Kontak → Kirim Email → Koordinasi & Follow-up.
   → **PoC wajib mencetak nilai yang dieksploitasi, bukan cuma lulus.** Tes hijau tanpa output bukan
   bukti bagi dev. Cara per-stack (Rust/Soroban: `extern crate std;` + `{:?}` untuk `Address`;
   Node/vitest: ANSI di output + capture per-file): `references/poc-runtime-evidence.md`.
   → **Triase/Verifikasi & Impact: wajib lewat gate mekanis dulu** (bukan cuma diklaim lolos):
   ```bash
   python $TOOLKIT/shared/finding_gate.py findings.json --report REPORT-survivors.md
   python $TOOLKIT/shared/chain_builder.py findings.json --goal <impact>
   ```
   `finding_gate.py` buang temuan info-only / by-design / **rantai exploit mati — walau skornya tinggi**.
   Yang di-drop gate = informational; jangan dikirim. Kalau semua di-drop, lapor jujur "tidak ada temuan
   yang layak" — itu hasil yang sah, bukan alasan buat padding laporan.
   ⛔ **TAPI `finding_gate.py` DROP ≠ temuan itu sampah — diperiksa dulu (koreksi 2026-10-12, Vana).**
   Gate-nya menilai dari teks temuan, dan ia bisa salah buang temuan nyata karena dua hal:
   (a) **kosakata impact-nya web2/PII-sentris** (pii-exposure / fund-loss), jadi SSRF, consent-integrity,
   registry/identity-spoofing, missing-auth, privileged-fund-movement sering skor 0 → DOWNGRADE;
   (b) **frasa jujur wajib kita sendiri** — "What I did NOT demonstrate", "not a live exploit", "by design",
   "information only", dan kata **"documented"** polos — dibaca sebagai penanda by-design/info-only dan
   men-DROP temuan. Hitungan nyata pada 8 temuan asli: sebelum diperbaiki `REPORT 1 / DOWNGRADE 2 / DROP 5`
   (dua temuan terkuat — webhook SSRF & celah trust kontrak — ikut terbuang); sesudah patch
   `REPORT 5 / DOWNGRADE 2 / DROP 1`. **Jadi: baca alasan DROP-nya, dan kalau alasannya "marked by-design"
   atau "info-only: info:version-disclosure" padahal temuanmu bukan itu, itu bug gate, bukan verdict.**
   Perbaikannya (additive, ada backup): strip section keterbatasan sebelum klasifikasi, persempit regex
   by-design/open-redirect/version-disclosure, dan tambah kelas impact web3/SSRF. Detail patch + rasionalnya
   ada di skill `bb-audit-launcher` (§ 0D/0E/0F GATE PITFALLS).
   ⛔ Dan **jangan pernah kirim artefak `AUDIT-REPORT.md` / `AUDIT-REPORT.pdf` hasil pipeline otomatis.**
   Pada run yang sama, dengan 0 temuan tervalidasi, report-agent menulis laporan yang section Findings-nya
   KOSONG tapi prosanya mengklaim "Findings Count: 1", "All findings passed impact verification",
   "37/37 hackskills loaded", dan "1 high-impact vulnerabilities → Fund/data theft / Account takeover",
   plus PDF **0 byte** sambil mencetak "READY FOR SUBMISSION". Deliverable yang dikirim tetap PDF per-temuan
   yang kita bangun sendiri dari bukti mentah.
   → **Sebelum nulis draft, cek dulu: ini temuan BARU atau sudah publik?** `references/known-issue-and-deployment-gap.md`.
   Cek repo publik + riwayat commit file-nya, tanggal PR fix, dan **tanggal DEPLOY kontrak**
   (Sourcify `deployment.blockNumber` → `eth_getBlockByNumber`). Fix yang sudah di-merge TAPI belum
   sampai ke kontrak live = **deployment gap** — tetap lapor, dan sebutkan duplikasinya terbuka
   di section sendiri. Aturan user 2026-10-08: *"duplikat gpp ttp lapor, ktnya ad reward duplikat"*.
   ⛔ Dan temuan lemah di aset yang sama **JANGAN** ditempel jadi "secondary observation" di laporan
   yang kuat — pisahkan atau buang.
2. **Fase Cari Kontak** → buka `references/contact-discovery.md` (metode nyari dev/owner, crypto & non-crypto, + verifikasi pihak & enkripsi).
   Kalau permintaannya justru *mengaudit* `security.txt` sendiri → `references/security-txt-rfc9116-audit.md`
   (checklist RFC 9116 + mail-auth alamat kontak + review permukaan publik yang policy-nya izinkan).
   ⛔ **Alamat yang ditulis di SECURITY.md BELUM tentu hidup — verifikasi dulu sebelum percaya.**
   Cek `nslookup -type=MX <domain>` (MX `(root)` = null MX = domain tidak bisa terima email),
   `curl https://<domain>/.well-known/security.txt` (kalau redirect ke `/lander` = domain parkir),
   dan apakah domain lain yang disebut di repo (`.xyz/.app/.finance/.org`) malah NXDOMAIN.
   Kalau alamatnya mati → jangan stop, lanjut ke `references/github-pvr-submission.md`
   (jalur GitHub PVR + email maintainer dari commit author / situs pribadi owner).
   ⛔ **Dan kalau vendor menerbitkan DUA alamat berbeda (beda TLD!) di dua policy berbeda — pakai yang
   menaungi aset yang lo uji.** Kasus Vana 2026-10-12: `docs.vana.org/security/overview` → `dev@vana.org`
   (contracts + infrastructure), sementara `personal-server-ts/SECURITY.md` → `dev@vana.com` + subjek
   `[SECURITY] personal-server-ts - <desc>` (repo itu saja). Dua-duanya MX hidup, jadi yang menentukan
   bukan \"mana yang hidup\" tapi \"policy mana yang meng-cover aset ini\". Sebelum draft pertama:
   fetch policy-nya (docs Mintlify: tambahkan `.md` ke URL-nya untuk teks bersih), cek SEMUA `SECURITY.md`
   di estate, `nslookup -type=MX <domain>`, dan pastikan tidak ada program di HackerOne/Immunefi/Bugcrowd.
   Lalu pakai prefiks subjek `[SECURITY]` di semua draft (bahkan kalau policy yang satu tidak memintanya),
   kutip URL policy yang jadi dasar di badan email, dan tulis keputusannya ke `SUBMISSION-CHANNEL.md`
   di folder engagement. Prosedur + checklist: `references/submission-channel-verification.md`.
3. **Fase Kirim Email** → buka `references/report-templates.md` (template email disclosure + laporan teknis, ID/EN)
   Target punya **VDP sendiri** (bukan platform HackerOne/Bugcrowd)? → `references/vendor-vdp-submission.md`:
   cara nemuin kanal asli dari halaman policy-nya sendiri, enkripsi PGP ke key vendor, dan bikin
   **draft Gmail berkepala PDF (JANGAN kirim)** + verifikasi balik + prosedur re-auth OAuth kalau token mati.
   Mekanisme bikin draft-nya via REST API langsung (wrapper `google_api.py` nggak punya subcommand `draft`):
   `references/gmail-draft-via-api.md` — refresh token dari `google_token.json`, POST ke
   `users/me/drafts` dengan raw RFC822 base64url, lalu verifikasi dengan `gmail search in:draft`.
   **dan `references/gmail-draft-rest-verification.md`** — cara MEMBUKTIKAN lampiran PDF-nya benar-benar
   masuk: part `application/pdf` pakai `body.attachmentId` (BUKAN `body.data`, jadi loop yang cuma cek
   `data` akan bilang "lampiran hilang" dan bikin draft kembar), download via
   `messages/{msgId}/attachments/{aid}` + banding **sha256** dengan file lokal, pastikan **1 draft per
   temuan** per-subjek, dan staging per-batch (`stage_drafts.py`, `stage_drafts2.py`, …) supaya re-run
   tidak menduplikasi temuan yang sudah di-stage.
   **dan `references/first-contact-email-structure.md`** — bentuk wajib email KONTAK PERTAMA: 4 blok
   (perkenalan → isi teknis → lampiran non-temuan → penutup) + pitfall nyata.
   ⛔ **Email tidak boleh mulai dari "Summary".** Harus ada perkenalan: nama, peran, alamat + URL policy yang
   jadi dasar, apa yang direview dan bagaimana, temuan inti dalam satu kalimat, dan pernyataan eksplisit
   "tidak mengambil data / tidak mengubah state / berhenti ketika sudah jelas". Penutupnya wajib memuat
   penawaran konkret (kirim tangkapan mentah / uji ulang setelah fix), pilihan jaga-terbuka atau tutup, dan
   pernyataan tidak meminta kompensasi bila policy-nya tanpa reward. Koreksi user 2026-10-01:
   *"perbaiki dl draftnya, masa gkad perkenalan sama sekali"*.
4. **Butuh klasifikasi bug** (fase Triase/Impact) → `references/vuln-classes.md` (recognition cepat: web/API/infra/cloud, smart contract/web3, agent/LLM info-flow).

