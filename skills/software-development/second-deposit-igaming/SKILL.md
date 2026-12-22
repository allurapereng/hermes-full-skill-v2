---
name: second-deposit-igaming
description: 'Use when analyzing casino FTD second-deposit exports.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [igaming, casino, crm, second-deposit, ftd, analytics]
triggers: [второй депозит, FTD to STD, second deposit analysis, analisis depo kedua kasino]
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [igaming, casino, crm, second-deposit, ftd, analytics]
    related_skills: [data-storytelling, xlsx]
---

# Second deposit igaming

## When to Use

- Pengguna bertanya kenapa FTD tidak kembali, second deposit/STD, FTD-to-STD, atau minta analisis ekspor depo kasino.
- Ada ekspor CSV/XLSX (deposits + attempts; opsional withdrawals, bonuses, bets, players) atau minta daftar FTD terbaru untuk CRM.
- Pengguna tidak tahu harus ekspor apa → tunjuk `examples/export-queries.sql` dan `examples/export-example.xlsx`.
- Frasa asli: "второй депозит", "STD", "почему FTD не возвращаются", "разбери депозиты", "second deposit", "FTD to STD", "/second-deposit".

Bukan untuk: data betting tanpa konteks deposit, analisis churn non-kasino, atau mengirim pesan/CRM otomatis (skrip tidak mengirim apa pun).

## Alur

- Не отправляй данные никуда: никаких загрузок, веб-сервисов и внешних API.
- Если пользователь сам вставил строки с данными игроков в чат, не повторяй их в ответе.
- **Найди выгрузки.** Спроси папку, если пользователь ее не назвал.
- **Посмотри структуру:** `python3 scripts/sd_inspect.py <папка или файлы>`.
- **Собери `mapping.json`** в папке с выгрузками.
- **Прочитай `summary.json`** и ответь коротко:
- **mapping.json** с масками и `"latest": true` у каждого файла (как в `mapping-csv-example.json`). Проверь одним ручным запуском.
- **Задача.** Полный путь к python3 покажет `which python3`. Mac и Linux, добавить строку к существующим, не стирая их:
- Examples
- Limitations
- Security & Safety Notes
- Review boundaries

## Aturan kerja

- The user asks why FTDs do not come back, asks about the second deposit, STD or FTD to STD, or asks to analyze casino deposits.
- The user provides deposit exports (CSV or XLSX) or wants a daily list of recent FTDs without a second deposit for CRM.
- The user does not know what to export: the skill points to the sample workbook and the SQL queries in `examples/`.
- Original trigger phrases: "второй депозит", "STD", "почему FTD не возвращаются", "разбери депозиты", "second deposit", "FTD to STD", "/second-deposit".
- The number of reasons depends on the files: deposits with all attempts are the minimum, and one query with deposits and withdrawals covers 7 of 12 reasons.
- Google Sheets links are not opened: the user downloads the workbook as XLSX.
- No uploads, web services or external APIs. Scripts write results to `<folder>/second-deposit/`.
- The optional daily schedule adds a crontab line (or a Windows scheduled task) only after explicit user consent, because it is a persistent change to the user's computer.
- Выгрузок нет, но хочется посмотреть: `python3 scripts/make_demo.py <папка>/demo --xlsx` создаст вымышленную книгу `export.xlsx` в формате примера и готовый `mapping.json`, переходи к шагу 4.
- Колонки с именами, email, телефонами, адресами никогда не сопоставляй. Если обзор их показал, скажи пользователю, что они не нужны и в следующий раз их лучше не выгружать.
- STD за окно и норма (STD игроков без проблемных сигналов);
- срезы из `segments`, если есть;
- главные показатели из `metrics`: второй депозит за 24 часа и 7 дней, апрув кассы, доля выводов и отклоненных выводов, Sum Dep на одного FTD, динамика по неделям из `weekly`;
- оговорки из `caveats` простыми словами: чего не хватает в данных и что добавить в выгрузку.
- **Разница групп** описательная: журнал хранит назначение, а не факт контакта. Нельзя объявлять причинный эффект или дополнительную выручку без проверки эксперимента.
- **Сценарий показывает, где теряются игроки, а не доказывает причину.** Причину проверяет тест с контрольной группой.

## Perintah kunci

```
show the second-deposit skill demo
why don't our FTDs come back? exports are in ~/Downloads/exports
build today's FTD list from the fresh export
```

## Rujukan

- references/asli.md
- references/data.md
- references/geo_rules.json
- references/geo_rules.md
- references/scenarios.md
- scripts/make_demo.py
- scripts/make_example.py
- scripts/sd_analyze.py
- scripts/sd_common.py
- scripts/sd_geo.py
- scripts/sd_inspect.py
- scripts/sd_report.py
- scripts/sd_xlsx.py

## Verifikasi

- Jalankan `scripts/make_demo.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Alur kerja
1. Minta folder ekspor; jangan pernah menempelkan baris pemain ke chat.
2. `python3 scripts/sd_inspect.py <folder>` → baca nama kolom/tipe/agregat (nilai sel ditahan).
3. Tulis `mapping.json` di folder ekspor (mulai dari `examples/mapping-csv-example.json`), `"latest": true` pada satu berkas per jenis data; kolom nama/email/telepon/alamat tidak dipetakan.
4. `python3 scripts/sd_analyze.py --mapping mapping.json --out second-deposit --lang en`.
5. Baca `second-deposit/summary.json`; jawab ringkas: STD, metrik 24 jam/7 hari, caveat.
6. Daftar CRM: `--rescue-hours`; `--confirmed-contact-eligibility` hanya bila flag RG terpetakan; `--verified-country-rules` hanya setelah aturan negara dicek di sumber primer.
7. Tanpa data: `python3 scripts/make_demo.py demo --xlsx` → `demo/export.xlsx` + `demo/mapping.json`.

## Perintah nyata
```bash
python3 scripts/sd_inspect.py ~/Downloads/exports
python3 scripts/sd_analyze.py --mapping ~/Downloads/exports/mapping.json --out ~/Downloads/exports/second-deposit --lang en
python3 scripts/make_demo.py /tmp/sd-demo --xlsx --players 500
python3 scripts/sd_analyze.py --mapping /tmp/sd-demo/mapping.json --out /tmp/sd-demo/second-deposit --check
python3 scripts/sd_report.py --help
```

## Jebakan
- Link Google Sheets tidak dibuka; minta pengguna mengunduh XLSX.
- Skrip hanya standard library, butuh Python ≥3.9; cek `which python3`.
- Norma, forecast, dan uang baru muncul setelah hari ke-8 dan ≥50 FTD berumur >7 hari; ekspor 60–120 hari memberi hasil penuh.
- Jumlah sinyal tergantung berkas: deposits+attempts minimum; tambah withdrawals menutup 7 dari 12 alasan.
- Sinyal menunjukkan di mana pemain hilang, bukan sebab; klaim kausal butuh eksperimen kontrol.
- Folder `--out` ditimpa; pakai folder khusus per proyek dan cadangkan profil/log.
- `--as-of` default = attempt deposit terakhir; hasil bergeser kalau berkas bertambah.
- Jangan buka rescue log internal di spreadsheet sebagai ekspor.

## Verifikasi
- `make_demo.py` exit 0 dan `demo/summary.json` ada.
- `sd_analyze.py --check` pada demo lolos; jalankan 2× → angka sama.
- `sd_inspect.py` tidak mencetak nilai sel mentah (periksa keluarannya).
- Cocokkan `summary.json` metrics dengan hitungan manual satu segmen.

## Sumber
- https://github.com/igamingsychov/second-deposit-igaming
- https://docs.python.org/3/library/csv.html
- https://docs.python.org/3/library/zipfile.html
