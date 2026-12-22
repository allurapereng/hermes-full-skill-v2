---
name: docker-management
description: 'Use when kelola container, image, volume, dan Compose.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, docker, compose, container, cleanup]
triggers:
  - docker compose up
  - container restart
  - docker logs
  - docker system df
  - docker prune
dependencies:
  - docker-engine
  - docker-compose-v2
metadata:
  hermes:
    category: devops
---

# Docker Management — operasi harian

Operasi container, image, volume, network, dan stack Compose. Fokus skill ini adalah **menjalankan dan
membereskan**, bukan eskalasi/kontainer escape (lihat `docker-container-escape`).

## When to use

- Menyalakan, menghentikan, restart, atau membaca log container dan stack Compose.
- Build/pull image, tag, push, atau membersihkan disk Docker yang penuh.
- Debug container yang langsung mati, port bentrok, atau beda UID volume.
- Meninjau Dockerfile dan menulis stack Compose kecil (app + db + proxy).

Bukan untuk: keluar dari container atau eksploitasi runtime (`docker-container-escape`), orkestrasi
Kubernetes, atau build multi-arsitektur besar. Untuk data volume yang tidak boleh hilang, baca bagian
Guardrail sebelum prune.

## Langkah kerja

1. Cek daemon dan Compose: `docker --version && docker compose version && docker info | head`.
2. Untuk stack: tulis `compose.yaml`, validasi `docker compose config`, lalu `docker compose up -d`.
3. Cek status dan log: `docker compose ps`, `docker compose logs -f --tail=100 <svc>`.
4. Masuk ke container untuk diagnosis: `docker compose exec <svc> sh` (image slim sering tanpa bash).
5. Sebelum cleanup, ukur: `docker system df` — catat kolom RECLAIMABLE.
6. Prune bertahap: container → image dangling → build cache; `-a` dan `--volumes` hanya setelah daftar
   isinya diperiksa. Ukur ulang `docker system df`.
7. Setelah perubahan, verifikasi port: `docker compose port <svc> 8080` atau `curl -fsS localhost:8080`.
8. Jika stack tidak sehat, `docker compose down` (tanpa `-v`) lalu `up -d`; jangan langsung `down -v`.

## Contoh

`compose.yaml` minimal dengan healthcheck dan volume bernama:

```yaml
services:
  app:
    build: .
    ports: ["8080:8080"]
    environment:
      DATABASE_URL: postgres://app:secret@db:5432/app
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    volumes: [pgdata:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      retries: 10

volumes:
  pgdata:
```

Cleanup yang terukur:

```bash
docker system df
docker container prune -f --filter "until=24h"
docker image prune -f                 # dangling saja
docker image prune -a -f --filter "until=168h"   # semua image tak terpakai > 7 hari
docker builder prune -f --filter "until=168h"
docker system df
```

Log container dan build:

```bash
docker logs --tail 100 -f <name>
docker inspect <name> --format '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}'
docker build -t app:$(git rev-parse --short HEAD) .
```

## Edge case (pitfalls)

- **`docker system prune -a --volumes`** menghapus volume bernama yang tidak dipakai container — bisa
  menghapus data DB. Jalankan `docker volume ls` dan `docker volume inspect` dulu.
- **`docker compose down -v`** menghapus named volume di file Compose; anonymous volume tidak dihapus
  default, tapi juga tidak otomatis dipasang lagi saat `up`.
- **`image prune -a`** menghapus image yang hanya dipakai container berhenti; image untuk rollback bisa
  ikut hilang. Pin tag + registry sebagai cadangan.
- **Container langsung keluar**: proses utama selesai/crash atau entrypoint salah; cek
  `docker inspect ... ExitCode` dan `OOMKilled`, lalu `docker run -it --entrypoint sh <image>`.
- **Port already allocated**: `docker ps` atau `ss -ltnp | grep :PORT`; jangan asal ganti port tanpa
  memperbarui firewall/proxy.
- **App tidak bisa diakses dari host**: bind ke `127.0.0.1` di dalam container; harus `0.0.0.0`.
- **Permission denied volume**: UID/GID beda; pakai `user:` di Compose atau perbaiki kepemilikan host.
- **Service saling tidak bisa resolve**: mereka harus di network yang sama dan memakai **nama service**
  sebagai hostname, bukan `localhost`.
- **Build cache tidak terpakai**: urutan layer salah; dependensi dulu, source belakangan, dan tambahkan
  `.dockerignore`.
- **Disk penuh karena log**: batasi `logging.options.max-size`/`max-file` di daemon/Compose.

## Guardrail

- Jangan pernah menjalankan `--volumes` atau `down -v` di host produksi tanpa daftar volume dan
  konfirmasi eksplisit.
- Jangan menjalankan image/Compose dari sumber tak tepercaya dengan `privileged: true`, `pid: host`,
  atau mount `/var/run/docker.sock` — itu jalan menuju `docker-container-escape`.
- Jangan menempelkan secret di `compose.yaml` yang di-commit; pakai env file di luar repo atau secret
  manager.
- Jangan prune saat ada job build/deploy yang sedang berjalan.

## Kriteria selesai

- [ ] `docker compose ps` menunjukkan semua service `running`/`healthy` (atau alasan jelas bila tidak).
- [ ] Port diuji dengan `curl`/`docker compose port`, bukan hanya status container.
- [ ] `docker system df` dicatat sebelum dan sesudah cleanup.
- [ ] Tidak ada volume/data yang dihapus tanpa daftar dan konfirmasi.

## Sumber

- https://docs.docker.com/engine/manage-resources/pruning (dangling vs `-a`, filter `until=24h`)
- https://docs.docker.com/reference/cli/docker/compose/down/ (`-v`, `--remove-orphans`, `--rmi`)
- https://docs.docker.com/reference/cli/docker/container/logs
- https://docs.docker.com/reference/cli/docker/compose/ps/

## Referensi

- `references/procedure.md`
