## 4d. Aturan fork baru (EIP/cap) — audit penegakannya di SEMUA jalur

Fork yang menambah batas baru (mis. `MaxTxGasLimit` EIP-7825, `MaxRLPBlockSize`) hanya aman bila
ditolak konsisten di lima titik. Periksa satu per satu dan jalankan test bawaan yang menamainya:

| Jalur | Yang dicari |
|---|---|
| txpool | cek batas **fork-aware** terhadap `nextBlockNum`, bukan blok saat tx diterima |
| wash | tx lama yang sudah di pool dibuang saat fork aktif (`wash`, metrik `txpool_washed_tx_count`) |
| packer | `Adopt` -> `ExecuteTransaction`; error => revert checkpoint + `badTxError` (tx tidak masuk blok) |
| runtime | tolak **sebelum** `BuyGas`/state write, sehingga penolakan murah dan deterministik |
| konsensus | `validateBlockBody` -> `ExecuteTransaction` error membatalkan validasi blok |

```bash
go test ./packer/... -run TestAdopt -v
go test ./txpool/... -run 'Gas|Interstellar|Limit' -v      # Wash/ForkAware/StrictlyAdd
go test ./runtime/... -run 'MaxTxGasLimit|Fork' -v
go test ./consensus/... -count=1                            # ValidateBlockBody + boundary
```

Kalau batas hanya ditegakkan di runtime/konsensus lewat eksekusi (bukan cek murah di
`validateBlockBody`), itu **observasi hardening**, bukan temuan: biayanya kecil dan dampaknya tidak
terukur. Tulis sebagai saran patch, jangan sebagai laporan.

