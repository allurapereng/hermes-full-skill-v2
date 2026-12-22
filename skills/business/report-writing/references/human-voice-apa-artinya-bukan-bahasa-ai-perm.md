# HUMAN VOICE — APA ARTINYA "BUKAN BAHASA AI" (permintaan langsung operator ini)

## HUMAN VOICE — APA ARTINYA "BUKAN BAHASA AI" (permintaan langsung operator ini)

Operator meminta laporan yang *"seolah-olah kita manusia, bukan bahasa AI"*. Itu bukan hiasan: triager membaca
ribuan laporan mesin dan mengenali polanya dalam dua paragraf, lalu menurunkannya. Yang membedakan:

- **Tulis urutan kerja, bukan ringkasan berbunga.** "Saya memetakan API-nya, memperhatikan endpoint menjawab Origin apa pun,
lalu memeriksa cookie sesinya" lebih manusiawi daripada "During an assessment of the target's attack surface, a
misconfiguration was identified."
- **Alasan yang bisa diperdebatkan ditulis sebagai alasan, bukan klaim.** Sebutkan kenapa sesuatu itu penting
 ("kombinasi dua setelan yang sendiri-sendiri wajar jadi berbahaya bersama") daripada langsung melompat ke severity.
- **Batasi yang tidak terbukti, di paragraf yang sama.** Sebut apa yang TIDAK diuji (mis. "saya hanya membaca data akun uji
diri sendiri") — triager mempercayai laporan yang mengaku batasnya.
- **Hindari penanda mesin:** kalimat pembuka seragam di tiap bagian, tiga sinonim beruntun untuk satu hal, bullet
berisi satu kata, emoji, "In conclusion", "It is important to note", "I hope this helps", penutup yang merangkum ulang
seluruh isi.
- **Variasi panjang kalimat.** Kalimat pendek untuk fakta keras, kalimat panjang untuk alasan. Mesin menulis semua
kalimat dengan panjang seragam; itu tell paling gampang.
- **Satu detail spesifik mengalahkan tiga kalimat umum.** Nilai konkret (nama cookie, `SameSite=None`, satu angka,
satu header) jauh lebih meyakinkan daripada paragraf yang menjelaskan kelas kerentanan.

Bentuk yang sudah terbukti diterima: **Title → Severity (dengan vector) → Summary (2-4 paragraf mengalir, menyebut cara menemukan) →
Root cause (kenapa kontrolnya gagal) → Steps (blok perintah + respons mentah) → Impact (kuantifikasi + batas eksplisit) →
Evidence (daftar berkas/transkrip, bukan salinan) → Remediation (tindakan konkret) → Notes (kepatuhan: rate, akun uji sendiri,
hanya aset in-scope).** Kirim sebagai teks siap-tempel di chat, bahasa Inggris untuk badan, penjelasan chat tetap Indonesia.

