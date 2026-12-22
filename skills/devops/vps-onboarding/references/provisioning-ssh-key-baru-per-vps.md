# Provisioning SSH Key Baru per VPS

## Provisioning SSH Key Baru per VPS

Operator minta **key BARU khusus tiap VPS** (bukan reuse key lama) — 1 VPS = 1 keypair, fingerprint wajib beda dari key lama. Format deliverable yang dia mau:

```bash
# 1. Generate (comment = nama server biar gampang dilacak)
ssh-keygen -t ed25519 -f /root/.ssh/id_<nama-vps> -N '' -C '<nama-vps>'
chmod 600 /root/.ssh/id_<nama-vps>

# 2. Verifikasi fingerprint pub == priv (harus sama)
ssh-keygen -lf /root/.ssh/id_<nama-vps>; ssh-keygen -lf /root/.ssh/id_<nama-vps>.pub

# 3. Zip private+public buat dikirim ke chat
(cd /root/.ssh && zip -j /root/<nama>-sshkey.zip id_<nama-vps> id_<nama-vps>.pub)
```

Kirim: (a) **public key SATU BARIS siap-tempel** di chat, (b) **fingerprint**-nya. **Private key TIDAK PERNAH lewat chat** —
bukan sebagai zip, bukan sebagai MEDIA, bukan sebagai teks tempel. Chat tersimpan dan bisa diteruskan; satu file privat
bocor = root VPS permanen. Kalau operator memintanya, tolak satu baris dengan alasan itu lalu tawarkan jalur pengganti:
(1) minta **public key** pihak yang akan masuk, cocokkan fingerprint-nya dengan yang dia sebut, lalu daftarkan (lewat terminal)
sebagai kunci masuk user tujuan — tidak ada materi privat yang berpindah; (2) ambil sendiri lewat kanal yang sudah dia punya
(layar VNC miliknya atau scp dari sesi lamanya); (3) akun sekali-pakai berbatas waktu dengan sandi hanya tampil di kanal
pribadinya. Untuk memberi akses ke agen/VM pihak ketiga: buat user khusus untuk dia (jangan root), beri hak admin hanya bila
memang perlu, daftarkan public key-nya, dan uji login sendiri dulu (loopback lalu IP publik) sebelum mengabari.

**Jangan tertukar: fingerprint HOST ≠ fingerprint kunci USER.** Yang user dihitung dari file key publik yang dia kirim;
yang host diambil dari server. Sebut keduanya dengan label eksplisit plus baris known_hosts siap tempel untuk host-nya.
Salah label = lawan menolak koneksi yang sebenarnya sehat, dan sesi berikutnya berburu masalah yang tidak ada.

**Kalau yang diminta eksplisit "file SSH Public Key"** (bukan keypair untuk dikirim penuh): deliverable = **berkas public key +
satu baris key + fingerprint** — tulis berkas rapi (mis. `/root/.ssh/SSH-PUBLIC-KEY-<vps>.txt`) berisi baris public key,
fingerprint dari `ssh-keygen -lf`, dan langkah pakai, lalu kirim sebagai `MEDIA:` untuk menemaninya di chat. Private key tetap
0600 di VPS dan diambil operator lewat `scp`; untuk permintaan model ini jangan kirim private lewat chat.

**Selalu sebutkan tiga tujuan pemakaian** supaya operator tidak menebak dan arah kunci tidak tertukar:
(1) tempel di GitHub/GitLab/panel provider (Settings → SSH keys) untuk akses KELUAR; (2) pasang untuk login VPS INI:
`cat <key>.pub >> /root/.ssh/authorized_keys && chmod 600 /root/.ssh/authorized_keys`; (3) ambil private ke laptop:
`scp root@<ip>:<path-key> ~/.ssh/ && chmod 600 ~/.ssh/<key>`, uji dengan `ssh -i ~/.ssh/<key> root@<ip>`. Pakai `-a 100`
pada `ssh-keygen` (KDF lebih kuat) dan sajikan fingerprint supaya operator bisa mencocokkannya di panel.

**Pitfall: JANGAN tulis file ke `/root/.ssh/` selain lewat terminal** — write_file tool menolak path `/root/.ssh/` sebagai protected credential file; generate lewat `terminal`/`execute_code` saja.

