# lab-dvga.md — lab lokal (Damn Vulnerable GraphQL Application)

DVGA adalah aplikasi paste-bin GraphQL yang sengaja rapuh. Dipakai karena Juice Shop **tidak** punya
`/graphql` (lihat Jebakan di SKILL.md).

## Jalankan

```bash
mkdir -p ~/.hermes/labs/gql-lab && cd ~/.hermes/labs/gql-lab
docker run -d --rm --name gql-lab -p 8891:5013 nprashiyer/dvga:latest
sleep 7
docker logs gql-lab 2>&1 | tail -3     # harus "Running on http://0.0.0.0:5013/"
```

Image `dolefv/dvga` (upstream) pada sesi ini **gagal ditarik** (`pull access denied`), sedangkan
`nprashiyer/dvga`, `jbauvinet/dvga`, dan `nvroot/dvga` berhasil. Ketiganya fork dari repo yang sama
(`Config.Labels.github` menunjuk `dolevf/Damn-Vulnerable-GraphQL-Application`), Python 3.7, port 5013.
Kalau salah satu gagal, coba berikutnya — jangan ubah port.

## Skema yang terbukti ada (v2.0-fork)

- `Query`: `pastes(public:Boolean)`, `paste(pId:String)`, `systemUpdate`, `systemDiagnostics(username,password,cmd)`,
  `systemHealth`, `readAndBurn(pId:Int)`
- `PasteObject`: `id,title,content,public,userAgent,ipAddr,ownerId,burn,owner,pId`
- `OwnerObject`: `id,name,paste,pastes`
- `Mutations`: `CreatePaste`, `DeletePaste`, `UploadPaste`, `ImportPaste`

Siklus untuk uji kedalaman: `PasteObject.owner` → `OwnerObject.pastes` → `PasteObject.owner` …
Catatan: `OwnerObject.pastes` **tanpa** argumen `public`; `Query.pastes` menerimanya.

## Batas yang terukur (jangan ditebak ulang)

| metrik | nilai |
|---|---|
| kedalaman 2 | 1 475 B, 0,021 s |
| kedalaman 10 | 7 731 B, 0,068 s |
| kedalaman 30 | 23 371 B, 0,20 s — masih `200`, tanpa pesan batas |
| alias 100 / 500 / 1 000 / 2 000 | 0,82 s / 4,40 s / 9,66 s / 15,99 s |
| timeout klien yang dipakai | `-m 20` (rutin), `-m 120` (alias ≥1 000) |

## Data contoh

`pastes(public:true)` mengembalikan 10 baris seed (judul "This is my first paste", owner `Cinda`,
`Beverley`, `Hedvig`, …). Tidak perlu login untuk jalur baca.

## Bersihkan

```bash
docker rm -f gql-lab
docker ps -a --filter name=gql-lab    # harus kosong
```

Log pembersihan dicatat di `verification.md` bagian akhir.
