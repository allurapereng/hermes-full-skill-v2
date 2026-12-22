# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint` (0 masalah, 0 benturan).
- Uji tembak: pemicu 5/5 · mirip 3/3 tidak terpilih (mirip dijawab hajar-kontrak, token-position-math, wallet-seed-scanner).
- Eksekusi kering NYATA lewat RPC lokal: `eth_chainId` → `0x2105` (Base, 8453).
  Receipt tx `0x5a089656…dfb0` → 2 log; Transfer `topic0=0xddf252ad`, `topic1=40019aeb…34a0`.
  Artinya jalur topic1 (pembayar/penerima sesungguhnya) terbukti bisa dibaca, sementara `tx.from` hanya relay.
- Uji kasus salah: alamat tanpa riwayat → 0 baris (dipakai sebagai kontrol negatif).
- Token budget: SKILL.md 4,8 KB + 2 rujukan.
