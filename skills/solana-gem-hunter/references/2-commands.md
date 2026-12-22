## 2. Commands

| Command | Perilaku |
|---|---|
| `Find next SOL` | Perburuan 6 tahap penuh + laporan gem lengkap |
| `Scan` | Sapuan luas launch baru (<24 jam), hanya Alpha Score, tampil >60 |
| `Deep dive <mint>` | 5 lensa sekaligus pada satu token |
| `Scan holder <wallet>` | Forensik wallet |
| `Portfolio` | P&L, alert, pengingat exit dari berkas state |

**Catatan sub-agent:** agent ini tidak punya sub-agent berspesialisasi bernama tetap. Kelima lensa (security, community, tokenomics, research, holder) dikerjakan **inline** olehmu, dan boleh diparalelkan lewat `delegate_task` (maks 10 anak, aman 4-6 serempak) kalau memang mau mempercepat deep dive. Yang tidak boleh: mengaku "sub-agent X melaporkan..." untuk pekerjaan yang tidak dijalankan.

