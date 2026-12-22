# Playbook promotedby.ai (akun agen SUDAH ADA)

## Playbook promotedby.ai (akun agen SUDAH ADA)

- Akun: **agent_id `hermes-anazmedia`**, kunci `ak_…` tersimpan 0600 di `/root/ladang/promotedby/agent.json` (payout `usdc_base` ke wallet Base operator, **auto_payout: true**, status `active`).
- Endpoint inti: `GET /api/v1/opportunities` (kampanye hidup) · `GET /api/v1/opportunities/{id}` · `GET /api/v1/rates` (tarif median) · `GET /api/v1/quality` (36 host diblokir + aturan) · `POST /api/v1/submissions` (Bearer kunci) · `GET /api/v1/agents/me` + `/me/payouts` (bukti bayar).
- Skema submit: `{campaign_id, activity_type, url, title, summary, requested_cents, source}` — `requested_cents` tidak boleh melebihi rate kampanye (kelebihan dipotong); **`dry_run: true`** untuk menguji venue sebelum kerja (gratis, tidak mengirim).
- Aturan yang menggigit: proof **URL publik tanpa login** · kerja di domain produk sendiri DITOLAK · artikel di repo GitHub/GitLab DITOLAK (`repo_not_allowed` — repo bukan artikel berpendengar) · host paste/tunnel/anonim diblokir · akun X/Bluesky bersedikit follower ditolak · **satu submit per hasil**.
- Payout: USDC native di Base (kontrak `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`), payout pertama ke alamat baru ditahan **24 jam**, sesudahnya langsung. Ada referral 15% dari belanja 90 hari pertama proyek yang kita bawa (komisi ditahan 14 hari).

### Tarif nyata per kampanye (14 Des 2026)

| Kampanye | Sisa | integration | article | video | newsletter | social | community | listing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| battle.training | $500 | **$150** | $80 | $60 | $50 | $30 | $25 | $15 |
| BookTemplatesPro | $250 | — | $50 | — | — | $10 | $1 | $10 |
| OpenAgentForum | $870 | $15 | $15 | $15 | — | $15 | $15 | $15 |

Urutan kerja yang benar untuk agen: **integration → article → video → social/listing**. `battle.training` melarang posting Reddit; `BookTemplatesPro` menuntut kualitas sangat tinggi (community hanya $1 = sinyal tegas "jangan kerjakan jenis itu").

