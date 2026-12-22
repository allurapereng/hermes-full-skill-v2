---
name: monetization
description: 'Use when SaaS pricing, plans, or paywalls need designing.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [pricing, saas, subscriptions, stripe, paywall]
triggers:
  - "tentukan harga, paket, atau paywall untuk produk SaaS"
  - "implementasi subscription/usage billing di Stripe"
dependencies:
  - stripe CLI atau SDK (python/node)
  - STRIPE_SECRET_KEY dan STRIPE_WEBHOOK_SECRET di env
metadata:
  hermes:
    category: software-development
---

# Monetization — Harga, Paket, Paywall

Harga adalah keputusan positioning: produk harus menyelesaikan masalah nyata,
lebih baik dari alternatif, harganya terasa adil, dan ditagih pada momen yang natural.

## When to Use

- Memilih model pendapatan (flat, per-seat, tiered/usage) dan batas free vs paid.
- Merancang halaman harga, paywall, trial, atau alur upgrade/downgrade.
- Mengimplementasikan subscription dan webhook di Stripe.

- Bukan untuk: proyeksi keuangan investor (`investor-materials`), capaian organik `x402` (`x402-seller-endpoint`), atau diskon/iklan e-commerce (`shopify`).

## Langkah kerja

1. Hitung nilai ekonomi yang diterima user; targetkan capture 10–30%.
2. Validasi willingness-to-pay dengan wawancara, lalu uji 3 price point.
3. Pilih value metric (seat, usage, fitur) dan batasi jumlah paket (2–3 + enterprise).
4. Modelkan: free → trial → paid; tentukan apa yang dikunci paywall.
5. Implementasi di Stripe: product → price → subscription → webhook.
6. Ukur trial-to-paid, churn, expansion; pasang alert churn sebelum cancel.

```bash
stripe products create --name "Pro" -d "description=Paket pro"
stripe prices create --product prod_XXX --unit-amount 2900 --currency usd \
  -d "recurring[interval]=month"
stripe listen --forward-to localhost:4242/webhook
stripe trigger customer.subscription.updated
```

```python
import os, stripe
stripe.api_key = os.environ["STRIPE_SECRET_KEY"]
STRIPE_WEBHOOK_SECRET = os.environ["STRIPE_WEBHOOK_SECRET"]

PLANS = {"free": None, "pro": os.environ["STRIPE_PRICE_PRO"],
         "business": os.environ["STRIPE_PRICE_BIZ"]}

def create_customer(email: str, name: str, user_id: str) -> str:
    customer = stripe.Customer.create(email=email, name=name,
                                      metadata={"user_id": user_id})
    return customer.id

def create_subscription(customer_id: str, price_id: str, trial_days: int = 14):
    sub = stripe.Subscription.create(
        customer=customer_id,
        items=[{"price": price_id}],
        trial_period_days=trial_days,
        payment_behavior="default_incomplete",
        expand=["latest_invoice.payment_intent"],
    )
    return {"subscription_id": sub.id,
            "client_secret": sub.latest_invoice.payment_intent.client_secret,
            "status": sub.status}
```

## Jebakan

- Menagih sebelum user melihat nilai → activation mati.
- Harga terlalu rendah memberi sinyal kualitas rendah; terlalu banyak paket → paralisis pilihan.
- Trial tanpa kartu kredit menurunkan konversi; trial tanpa batas waktu mengundang abuse.
- Churn tak terlihat: tanpa sinyal (login terakhir, pemakaian turun) tidak ada kans win-back.
- Webhook wajib verifikasi signature; jangan memproses event tanpa cek.
- Proration saat upgrade/downgrade dan pajak (tax) sering terlupakan; uji dengan mode test dulu.

## Kriteria selesai

- [ ] Satu value metric jelas dan 2–3 paket dengan batas eksplisit.
- [ ] Harga diuji minimal 3 titik atau ada alasan kenapa belum.
- [ ] Alur checkout + webhook jalan di mode test (signature valid).
- [ ] Metrik trial-to-paid, churn, dan expansion terdefinisi.
- [ ] Tidak ada secret di kode/repo.

## Rujukan

- references/asli.md

## Sumber

- https://docs.stripe.com/subscriptions/pricing-models/tiered-pricing
- https://docs.stripe.com/billing/subscriptions/design-an-integration
- https://docs.stripe.com/billing/subscriptions/build-subscriptions
- https://chartmogul.com/reports/saas-conversion-report
