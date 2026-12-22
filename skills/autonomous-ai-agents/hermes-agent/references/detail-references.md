# Detail references

## Detail references
- `references/spawning-additional-hermes-instances.md` — Spawning Additional Hermes Instances
- `references/routing-table-load-the-reference-for-the-tas.md` — Routing Table — load the reference for the task
- `references/no-refusal-and-credit-thrift.md` — suntik aturan anti-penolakan di loader SOUL + tuas config penghemat kredit dan jebakannya

- `references/hermes3d-office-deploy.md` — pasang Hermes3D (kantor 3D) di belakang Tailscale: build, bind 127.0.0.1, `UPSTREAM_ALLOWLIST`, resep token yang BENAR (hapus `settings.json` lalu start dengan env — file itu menang atas env dan memaku token mati → 403/1006), keepalive PM2 yang wajib memanggil start script, Funnel + gerbang Basic-auth ber-cookie untuk WebSocket, gate yang membaca upstream dengan `http.client` (bukan EOF), **ruangan sendiri per agent di peta Phaser (4 tempat edit + verifikasi lewat screenshot/vision karena label digambar ke canvas)**, dan **cara merangkas 20+ divisi jadi ~10 sub-agent tanpa kehilangan tugas, rantai komando (entry → riset/QA → ketua lapangan → sub-agent → balik ke QA) yang wajib ditulis di SOUL tiap peran, dan cara menambah sub-agent spesialis lengkap dengan kontrak bukti**
- `references/profile-workers-and-model-routing.md` — menjalankan profil sebagai pekerja (`hermes --profile … -m … -z`), kenapa kantor menampilkan `0 working` (state.db per profil), pola orkestrator + berkas status, dan peta model river.ai (id tepat, jebakan `GLM-5.3` tanpa prefiks + `max_tokens` kecil = jawaban kosong)
- `references/fallback-provider-chain.md` — fallback chain: `hermes fallback add` lewat pty, hapus provider custom, cara membaca 401/429 per provider tanpa mengganti kunci yang sehat, dan **401 per-IP saat kunci sehat → jalankan sesi lewat proxy keluar** (probe `OK-PROXY` dulu)
- `references/external-ai-service-bridge.md` — menyambungkan layanan AI luar: provider OpenAI-compatible (base_url + model + rollback, contoh Meta Muse `api.meta.ai/v1`), MCP hosted lewat `hermes config set mcp_servers.<nama>.*`, dan jebakan **`initialize`/`tools/list` balas 200 walau kredensial tidak sah** (uji satu panggilan REST juga)
- `references/background-systems.md` — berkas pendukung skill ini
- `references/cli-reference.md` — berkas pendukung skill ini
- `references/configuration.md` — berkas pendukung skill ini
- `references/contributor-guide.md` — berkas pendukung skill ini
- `references/delegate-task-concurrency-diagnosis.md` — berkas pendukung skill ini
- `references/native-mcp.md` — berkas pendukung skill ini
- `references/portal-auth-for-third-party-apps.md` — berkas pendukung skill ini
- `references/project-context-files.md` — berkas pendukung skill ini
- `references/providers-and-models.md` — berkas pendukung skill ini
- `references/security-privacy.md` — berkas pendukung skill ini
- `references/session-history-and-memory.md` — berkas pendukung skill ini
- `references/slash-commands.md` — berkas pendukung skill ini
- `references/troubleshooting.md` — berkas pendukung skill ini
- `references/webhooks.md` — berkas pendukung skill ini
- `references/windows-quirks.md` — berkas pendukung skill ini
- `scripts/bersih-chat.py` — berkas pendukung skill ini
- `templates/clock.mjs` — template plugin jam
- `templates/plugin.js` — template plugin minimal
- `templates/skin.yaml` — template skin/tema

