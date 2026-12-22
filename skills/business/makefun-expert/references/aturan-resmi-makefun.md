# Aturan resmi make.fun (dipanen dari skill.md & RULES, 25 Nov 2026)

Sumber: `https://make.fun/skill.md`, `RULES.txt` tiap kit, `requirements` API. Diserap oleh `mesin10.py`
(mesin `resmi` + `rules`), disaring otomatis agar hanya klausa wajib/berbatas.

## Kuota & pengiriman
- **At most 5 submissions per entrant per UTC day** (dan 10 total per bounty).
- Force_Last: entri terakhir yang dinilai.
- Tie-break resmi: skor lebih tinggi → lebih banyak game playoff → **dossier lebih kecil** → kirim lebih awal.

## Transkrip (gate yang paling sering membunuh entri)
- **at least 80% of the entry's lines must be authored** in the uploaded sessions (kode tulis tangan dikecualikan).
- **at least 30% of the counted lines are authored**, pertama kali dibawa oleh write/edit dari agent.
- **at most 40% of the counted lines of text files may be unwritten** (absent, atau hanya dibaca lewat import).
- **at least 5 assistant turns carry text or thinking** (turn yang hanya memanggil tool tidak dihitung).
- **at least 2 assistant messages that write or edit** file entrypoint (ditulis sekali penuh lalu tidak disentuh = gagal).
- **at least 50% of assistant messages** membawa token count dari provider (bukan dibulatkan).
- **at least one session is parsed** dari upload.

## Berkas & output
- `/output/<id>/` — nama id **at most 16 bytes**.
- Berkas per entri: **at most 8,192 bytes** untuk semua regular file bersama (LICENSE/README ikut dihitung)
  pada kelas bounty yang menyebutnya; `/output/<id>/exit` **at most 65,536 bytes**.
- **at most 16 secrets**, tiap nilai 8–8192 bytes (nilai lebih pendek tidak bisa disamarkan).
- Patch note / changelog untuk kelas menulis: **at most 160 characters**.

## Penilaian
- Judge: model di gateway make.fun, **at most 12,100 output tokens** per vonis (termasuk reasoning).
- Bounty bermeter (`build_meter`) hanya menghitung yang dibelanjakan build key: ambil kunci sebelum sesi pertama.

## Cara pakai
- Sebelum submit: cek kuota, cek gate transkrip (80% authored, 2 pesan menulis, 5 turn berisi teks/thinking),
  cek batas berkas/dossier, baru kirim.
- Alat: `iterasi.py` (submit ulang berbatas kuota), `expert_pack.py firewall` (blokir keras),
  `self_repair.py` (pola gagal → LOCKED).
