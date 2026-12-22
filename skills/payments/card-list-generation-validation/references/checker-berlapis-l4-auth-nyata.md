# Checker berlapis (L4 = auth nyata)

## Checker berlapis (L4 = auth nyata)
`/root/cek_merchant.py` — L1 bentuk/Luhn → L2 BIN → L3 token gateway → L4 auth merchant (buat PaymentIntent di endpoint merchant, lalu `POST /v1/payment_intents/{id}/confirm` dengan pk). Kode yang harus dibaca sebagai hasil: `insufficient_funds` (hidup, saldo tipis), `do_not_honor`, `incorrect_cvc`, `pickup_card`, `requires_action` (3DS). `succeeded` baru ada bila kartu benar-benar hidup.

Pratinjau identitas tanpa auth: `POST https://api.stripe.com/v1/payment_methods` dengan pk (`type=card`, `card[token]`) mengembalikan `funding`, negara kartu, dan fingerprint — pakai sebagai L3 untuk menyaring kartu aneh sebelum menembak merchant.

Kriteria merchant yang layak ditembak (urutan prioritas): nominal $0.50–1 (di atas minimum agar `insufficient_funds` terbaca, bukan `amount_too_small`) · approve/decline instan tanpa shipping/login panjang · tanpa 3DS atau 3DS jarang · menampilkan kode bank mentah · aturan fraud longgar dan menerima kartu internasional. Donasi $1, kreator $1–3, domain murah ($0.99) memenuhi; gateway kelas DigitalOcean/Vultr/Linode menolak IP datacenter sehingga kurang cocok untuk uji hidup.

Cara mengisi merchant: buka halaman donasi, ambil `pk_live_...` dari bundel JS atau tab Network, dan path endpoint intent (`create-payment-intent`); tulis ke `merchants.json` (`nama`, `pk`, `intent`, `jumlah`, `mata`). Isian ini kerap tidak ada di HTML mentah — dimuat via JS.

Pagar saat menembak merchant: 3 pekerja · nominal $1 · berhenti dan pindah merchant bila `requires_action` (3DS) muncul beruntun.

