# Template — Self-contained 9router + Qoder PAT setup prompt (hand to another agent)

Give this to a friend's AI agent so it can install Qoder PATs + combos on a 9router
instance **without any of your session history**. It is self-contained. Fill in the
`[paste PAT lu di sini]` section and hand it over. Written in the operator's style
(Indonesian, direct); adapt language if needed.

```text
Lu adalah expert 9router / omnirouter. Gue punya beberapa Personal Access Token (PAT) Qoder yang harus lu pasang bener di 9router yang udah keinstall di server gue. Kerjain dengan teliti, jangan asal, dan jangan ngerusak config yang udah ada.

=== KONTEKS SERVER ===
- 9router jalan di port 20127 (cek dulu, jangan asumsi 20128)
- Login dashboard: POST /api/auth/login pake password yang gue kasih (atau cek INITIAL_PASSWORD di .env)
- Session cookie simpen ke file
- DB ada di /root/.9router/runtime/db/data.sqlite (bisa dibaca via node:sqlite read-only)
- CLI token ada di /root/.9router/runtime/auth/cli-secret

=== PAT YANG DIPASANG ===
[paste PAT lu di sini, satu per satu]

=== CARA PASANG (WAJIB) ===
1. Tiap PAT = 1 connection TERPISAH. JANGAN dicampur/gabung jadi satu string.
2. Buat connection lewat API dashboard: POST /api/providers dengan payload:
   {"provider":"qoder","apiKey": "<PAT>","name":"Qoder N","priority":N,"isActive":true}
3. Priority diurutin dari yang tanggal reset/expired-nya PALING CEPET = priority 1 (biar gak hangus). Cek quota tiap PAT via GET /api/usage/<connection_id> → liat expiresAt/reset, urutin dari paling cepet.
4. Setelah dibuat, tes tiap connection: POST /api/providers/<id>/test → harus valid.
5. CATATAN PENTING: JANGAN tes lewat CLI langsung ke Qoder (bakar kuota trial). Cukup tes koneksi + verifikasi model.

=== VERIFIKASI MODEL ===
- Cek live model catalog Qoder: GET /api/providers/<id>/models → ini data ASLI dari server Qoder, bukan static.
- Bandingin sama daftar ini: qd/auto, qd/ultimate, qd/performance, qd/efficient, qd/lite, qd/qmodel_38max, qd/qmodel_latest, qd/qmodel, qd/kmodel_latest, qd/kmodel, qd/gmodel (GLM-5.3), qd/gm51model (GLM-5.2), qd/dmodel, qd/dfmodel, qd/mmodel.
- Kalau ada model yang ADA di server tapi BELUM ke-register di 9router (open-sse/providers/registry/qoder.js), tambahin, terus REBUILD (npm run build) + restart PM2 9router.
- JANGAN tambahin model yang gak ada di server (misal cmodel/Cantus) — itu model hantu, bakal error.

=== STRATEGI QUOTA (BIAR ANTI ERROR LIMIT) ===
- Set provider qoder → round-robin, stickyRoundRobinLimit 1 (tiap request ganti akun, rata)
- Fallback global → fill-first (kalau satu error/limit, otomatis pindah ke akun berikutnya)
- Caranya: GET /api/settings → merge providerStrategies.qoder = {"fallbackStrategy":"round-robin","stickyRoundRobinLimit":1} → PATCH /api/settings (bukan PUT, PUT 405)

=== COMBO (BUAT KAYAK STRUKTUR buddy-* YANG UDAH ADA) ===
Bikin combo set pake model Qoder:
- coder-brainstorm: qd/ultimate, qd/gmodel        (ide/arsitektur, 1M ctx)
- coder-execute: qd/dmodel, qd/kmodel              (nulis kode, DeepSeek-V4-Pro + Kimi-K2.7-Code)
- coder-review: qd/qmodel_38max, qd/gm51model      (review/bug hunt)
- coder-deploy: qd/performance, qd/qmodel_latest   (deploy/production)
- coder-daily: qd/dfmodel, qd/auto                 (cepat/murah)
- combo-coder-plus: [coder-brainstorm, coder-execute, coder-review, coder-deploy, coder-daily]  (master)
Cara: POST /api/combos {"name":"...","models":[...]}. Setelah bikin, set comboStrategies.combo-coder-plus = round-robin di settings.

=== VERIFIKASI AKHIR (WAJIB) ===
1. GET /api/providers → semua Qoder active, priority bener.
2. GET /api/combos → semua combo ke-register.
3. Test 1x doang (bukan CLI, lewat gateway 9router): POST /v1/chat/completions pake model combo-coder-plus, max_tokens kecil. Harus jawab. Ini bukti jalan.
4. Kasih laporan lengkap: daftar PAT yang valid, priority, strategi, combo, hasil test.

INGAT: JANGAN sentuh config/script yang gak diminta. JANGAN test di CLI (bakar kuota). Kerja teliti, verifikasi tiap langkah, lapor.
```

## Notes for the agent using this template
- The combo family names (`coder-*` + `combo-coder-plus`) and the round-robin/fill-first strategy are the operator's preferred convention (see `references/multi-connection-routing.md` for the underlying mechanics).
- The "JANGAN test di CLI" rule is a HARD operator constraint (trial quota burns) — keep it in any version you hand out.
- Verify against the receiver's ACTUAL instance with `GET /api/providers` + `GET /api/models` first — never assume the same providers/prefixes exist (`references/friend-vps-combo-setup.md`).
