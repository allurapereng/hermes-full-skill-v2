## Kredensial RPC: API key ≠ token endpoint (jangan tukar endpoint yang masih hidup)

Provider RPC (QuickNode/Alchemy/Helius) memberi **dua hal berbeda**: kunci dashboard dan URL endpoint.

- Endpoint RPC berbentuk `https://<nama-endpoint>.<chain>.quiknode.pro/<token-40-karakter>/`; kunci dashboard berbentuk `QN_…`.
  **Kunci dashboard tidak bisa ditempel ke path endpoint** → `401 {"error":"UNAUTHORIZED","instance":"<nama-endpoint>"}`.
- Sebelum mengganti `rpc_*` di setelan bot, uji kandidat dengan dua panggilan JSON-RPC termurah: `getHealth` lalu `getSlot`.
  Lulus = `result` berisi `"ok"`/angka. Gagal 401/403 = bentuk kunci salah atau endpoint belum ada; **jangan sentuh setelan produksi**.
- **Jangan menimpa endpoint yang sedang 200 dengan endpoint yang belum terbukti.** Satu 401 di jalur kirim membuat
  swap/transfer gagal senyap sementara panel tetap menampilkan "terhubung". Pola aman: uji → arsipkan nilai lama
  (`setelan.json.bak-token-<stempel>`) → tulis nilai baru → uji ulang → restart.
- Kunci baru disimpan `0600` di luar repo (`/root/.secrets/<provider>.key`, direktori `0700`); yang dilaporkan ke operator
  cukup sidik jari `sha256[:8]` + panjang, bukan nilainya.
- Kalau operator hanya memberi kunci tanpa URL endpoint, langkah pertama adalah meminta **HTTP Provider URL dari dashboard**
  (atau membuat endpoint baru) — tanpa host, kunci itu tidak bisa dipakai RPC mana pun.

