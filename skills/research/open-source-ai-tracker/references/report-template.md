# Template Laporan

```
# Ekosistem Open-Source AI — As of YYYY-MM-DD

Constraint keras: <VRAM/RAM per node, jumlah node, OS, ctx, tool-calling, lisensi>

## Ringkasan keputusan
<3-5 baris: apa yang dipakai, di node mana, kenapa>

## Tabel kandidat

| Kandidat | Kelas | Lisensi bobot | Kuantisasi | Memori / node | Angka benchmark (sumber) |
|---|---|---|---|---|---|

## Versus closed

| Kapabilitas | Kandidat lokal | Closed pembanding | Siapa menang |
|---|---|---|---|

## Batasan yang diketahui
- <single-source, kuantisasi, bug terbuka, rate limit, dll>

## Deployment terpilih
<perintah siap tempel dari references/deployment-recipes.md>

## Verifikasi pasca-deploy
- [ ] tool-call menghasilkan JSON valid
- [ ] request pada ctx-size penuh tanpa OOM
- [ ] `nvidia-smi` / `free -h` di bawah beban
- [ ] tokens/detik terukur: ___ tok/s
```
