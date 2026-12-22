---
name: museai-skills-notion
description: "Use when notion-cli drives the hosted Notion MCP server."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Notion (hosted MCP via notion-cli)

Berkomunikasi dengan halaman, database, dan workspace Notion lewat hosted Notion MCP
server (`https://mcp.notion.com/mcp`) memakai `notion-cli`. OAuth ditangani `authd`
(Dynamic Client Registration + PKCE S256); token disimpan di
`$JARVIS_HOME/user/auth/notion.json` — jangan diedit manual.

## When to Use

- Mencari, membaca, membuat, atau memperbarui halaman/database/block Notion dari sesi agen.
- Menyambungkan akun Notion pertama kali (status `not_connected` → authorize → connected).
- Menelusuri katalog tool MCP Notion (`list-tools`) lalu memanggil tool dengan argumen JSON.
- Bukan untuk: memakai Notion REST API langsung dengan integration token (pakai skill `notion`/`ntn`); bukan untuk mengedit file lokal Obsidian (`obsidian`); bukan untuk membaca halaman tanpa workspace yang terhubung.

## Tooling

```sh
notion-cli <subcommand> [options]
```

### Connection management

```sh
notion-cli status
notion-cli authorize-url
notion-cli exchange-code --code <code> [--redirect-uri <url>]
notion-cli refresh
notion-cli disconnect
```

### MCP operations

```sh
notion-cli list-tools
notion-cli call-tool --name <tool> --arguments-json '<json-object>'
```

`--arguments-json` **harus** JSON object; array atau scalar ditolak. Jalankan `list-tools`
lebih dulu untuk melihat katalog dan `input_schema` tiap tool.

## First-use setup flow

1. `notion-cli status`.
2. Bila `not_connected`: `notion-cli authorize-url`. Jika ada `connect_url`, ganti
   `<connect_url>` dan bagikan **persis** sebagai link Markdown `[Connect Notion](<connect_url>)`;
   jangan tempel URL mentah terpisah. Tunggu user menyelesaikan otorisasi.
3. Setelah user mengizinkan, browser diarahkan lewat Muse relay ke VM ini dan `authd`
   menukar code otomatis; agen lanjut saat token masuk.
4. `notion-cli status` lagi; saat `connected`, output menyertakan katalog tool MCP.

Relay tidak tersedia? Setelah menerima code, panggil
`notion-cli exchange-code --code <auth-code>`.

## Operating Rules

1. `notion-cli status` sebelum kerja MCP apa pun; bila belum `connected`, selesaikan setup dulu.
2. `list-tools` sebelum `call-tool` kecuali nama tool + bentuk argumen sudah diketahui. Jangan menebak nama tool.
3. `arguments-json` harus object; bungkus setiap argumen dengan benar (mis. `{"query":"roadmap"}`).
4. Konfirmasi niat user sebelum tool yang **mengubah** halaman, database, atau block.
5. Refresh token otomatis saat 401. Bila `call-tool` terus `unauthorized`, `notion-cli refresh` eksplisit atau minta user re-authorize.
6. Hasil baca mempertahankan field tanggal mentah Notion dan menambah bentuk UTC + lokal user untuk waktu pembuatan/edit dan properti tanggal berjam. Properti date-only tetap date.
7. Jangan pernah menulis token ke transcript, file repo, atau pesan; jangan hand-edit `notion.json`.

## Perintah nyata

```sh
# Cek koneksi dan katalog
notion-cli status
notion-cli list-tools | head -40

# Cari halaman
notion-cli call-tool --name search --arguments-json '{"query":"OKR 2027","filter":{"property":"object","value":"page"}}'

# Baca halaman
notion-cli call-tool --name fetch --arguments-json '{"id":"<page_id>"}'

# Re-authorize saat token rusak
notion-cli refresh
```

## Jebakan

- **Array/scalar di `--arguments-json`** → ditolak; selalu object.
- **Nama tool dikarang** → gagal; ambil dari `list-tools` dan ikuti `input_schema`.
- **URL connect ditempel mentah** → user tidak melihat tombol/link; pakai `[Connect Notion](...)`.
- **Status belum `connected`** → `call-tool` error; selesaikan handshake dulu.
- **401 berulang** → token expired/dicabut: `notion-cli refresh`, bila tetap gagal minta re-auth (jangan loop).
- **Mutasi tanpa konfirmasi** → bisa menimpa konten user; tunjukkan target + perubahan.
- **Date handling**: jangan "perbaiki" properti date-only menjadi timestamp; hanya properti berjam yang dapat turunan UTC/lokal.
- **`disconnect`** memutus akses; jangan panggil saat masih ada pekerjaan MCP.

## Verifikasi

- Jalankan `notion-cli status` setelah setup; harus `connected` dan katalog tool muncul.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developers.notion.com/docs/mcp
- https://developers.notion.com/docs/authorization
- https://developers.notion.com/reference/intro
