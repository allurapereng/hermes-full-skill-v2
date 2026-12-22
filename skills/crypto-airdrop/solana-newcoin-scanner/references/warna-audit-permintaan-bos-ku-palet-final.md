## Warna audit (permintaan bos ku, palet final)

- **LP Ratio**: >= 19% centang; < 19% ATAU tak terbaca silang. Koin yang masih
  di kurva -> teks "belum ada pool (masih di kurva)" (jangan taksiran liq/mcap).
- **Likuiditas**: > $999 centang; <= $999 atau tak terbaca silang.
- **Holders**: TERBACA = centang (angka apa adanya); tak terbaca = silang.
- **Token Program**: SPL klasik ✅; Token-2022 tanpa perluasan berbahaya ✅ +
  sebut perluasan ringannya; perluasan berbahaya (transferFeeConfig,
  permanentDelegate, nonTransferable, defaultAccountState, transferHook,
  mintCloseAuthority, confidential*, pausableConfig, scaledUiAmountConfig,
  interestBearingConfig) -> silang + namanya disebut; tak terbaca -> netral.

