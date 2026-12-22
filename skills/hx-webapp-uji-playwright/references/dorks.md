# Dork uji webapp (grep di berkas, bukan mesin pencari)

1. Id dan kelas yang bisa dipakai: `grep -rnoE 'id="[a-z0-9_-]+"' src/ | head -20`
2. Atribut uji khusus: `grep -rn 'data-testid' src/ | head -20`
3. Tombol tanpa nama: `grep -rn '<button[^>]*></button>' src/`
4. Form tanpa label: `grep -rn '<input' src/ | grep -v 'aria-label'`
5. Teks status yang bisa diharapkan: `grep -rn 'memuat\|loading\|siap\|berhasil' src/ | head`
6. Pemicu error buatan: `grep -rnE 'console\.(error|warn)' src/ | head`
7. Request gagal yang wajar (favicon/manifest): `grep -rn 'favicon\|manifest' . --include=*.html`
8. Rute server yang ada: `grep -rnE 'app\.(get|post)|route\(' server* src/ 2>/dev/null | head`
9. Handler async yang menunda render: `grep -rnE 'setTimeout|await fetch|\.then\(' src/ | head`
10. Titik masuk dev server: `grep -n '"dev"\|"start"' package.json`
11. Port yang sudah dipakai: `ss -ltn | grep ':88'`
12. Sisa bukti lama: `ls -d bukti-* 2>/dev/null`
