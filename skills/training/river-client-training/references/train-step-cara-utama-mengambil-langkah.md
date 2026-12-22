## train_step — cara utama mengambil langkah

```python
fb, opt = model.train_step(data, lr=1e-4, loss_fn="cross_entropy", grad_clip_norm=1.0)
print(fb.metrics["loss_mean"], opt.metrics.get("grad_norm"))
```

Semantik yang wajib diingat:

1. Forward-backward **dan** optimizer dikirim berurutan tanpa round-trip klien. Jika FB gagal, optimizer tetap jalan dan `model.step` sudah maju — `train_step` melempar error FB; pakai `submit_train_step` bila kedua hasil perlu diperiksa.
2. Setiap train step **membersihkan gradien** lebih dulu; `zero_out`/`return_logprobs` ditolak. Untuk akumulasi gradien pakai primitif: `submit_forward_backward(..., zero_out=True/False)` lalu `optim_step`.
3. `model.step` maju **saat submit**, bukan saat sukses.

Versi non-blocking untuk loop pipelined:

```python
p_fb, p_opt = model.submit_train_step(data, lr=4e-5, loss_fn="cispo", eps_max=6.0)
# ... siapkan batch berikutnya ...
fb = p_fb.result(); opt = p_opt.result()
```

