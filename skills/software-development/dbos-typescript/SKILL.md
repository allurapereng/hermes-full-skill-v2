---
name: dbos-typescript
description: "Use when building durable workflow apps with DBOS TS."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# DBOS TypeScript (durable workflows)

DBOS menjalankan workflow TypeScript sebagai kode biasa yang dipersist ke Postgres:
setiap step di-checkpoint, sehingga proses yang mati bisa pulih dari step terakhir.
Panduan ini untuk menambah DBOS ke app yang sudah ada, bukan mengganti arsitektur.

## When to Use

- Menambah durability/retry/resume ke alur TypeScript yang sudah ada (checkout, ETL, orkestrasi API).
- Membuat workflow + step, mengatur konkurensi lewat queue, atau komunikasi antar-workflow (event, message, stream).
- Menjalankan DBOS dari app eksternal (`DBOSClient`), atau menulis test untuk workflow.
- Bukan untuk: job queue generik tanpa kebutuhan recovery (pakai BullMQ/Temporal bila itu pilihan tim); bukan untuk mendesain schema Postgres biasa; bukan untuk workflow bahasa lain (Python pakai SDK `dbos`).

## Alur kerja

1. **Pasang & konfigurasi.** `npm install @dbos-inc/dbos-sdk@<verified-version>`; siapkan Postgres dan
   set `DBOS_SYSTEM_DATABASE_URL`. Panggil `DBOS.setConfig({...})` lalu `await DBOS.launch()`
   sebelum workflow pertama; semua queue dibuat **sebelum** `launch()`.
2. **Pisahkan workflow dan step.** Workflow = orkestrasi deterministik. Semua panggilan jaringan,
   baca/tulis file, random, jam, dan efek samping lain masuk step lewat `DBOS.runStep(fn, {name})`.
3. **Daftarkan.** `const wf = DBOS.registerWorkflow(myWorkflowFn)` (atau decorator `@DBOS.workflow()` /
   `@DBOS.step()` untuk class). Workflow ID bisa diberikan eksplisit lewat opsi `workflowID`.
4. **Kendalikan konkurensi dengan queue.** `new WorkflowQueue("task_queue", { workerConcurrency: 5 })`,
   lalu `DBOS.startWorkflow(wf, { queueName: queue.name })(arg)`. Tanpa override prioritas,
   dequeue FIFO; urutan selesai tidak dijamin.
5. **Komunikasi.** `DBOS.setEvent` / `DBOS.getEvent` untuk status key-value; `DBOS.send` / `DBOS.recv`
   untuk message; `DBOS.writeStream` / `DBOS.readStream` untuk stream hasil. Semua dari workflow, bukan step.
6. **Operasi hidup-mati.** `DBOS.cancelWorkflow(id)` menghentikan di awal step berikutnya (dan
   membatalkan child workflow); `DBOS.resumeWorkflow(id)` melanjutkan dari step terakhir;
   `DBOS.forkWorkflow(id, stepID)` memulai cabang dari step tertentu (`DBOS.listWorkflowSteps(id)`).
7. **App eksternal.** `DBOSClient.create({ systemDatabaseUrl })` → `send`, `getEvent`, `readStream`,
   `retrieveWorkflow`, `listWorkflows`, `cancelWorkflow`, `resumeWorkflow`; panggil `destroy()` di akhir.
8. **Test.** Unit: mock `@dbos-inc/dbos-sdk`, `registerWorkflow` harus mengembalikan fungsi apa adanya.
   Integrasi: Postgres nyata + `DBOS.launch()`/`shutdown()` per suite; jangan berbagi state antar test.

## Perintah nyata

```bash
npm install @dbos-inc/dbos-sdk@<verified-version>
export DBOS_SYSTEM_DATABASE_URL=postgres://user:pass@localhost:5432/dbos
```

```typescript
import { DBOS, WorkflowQueue } from "@dbos-inc/dbos-sdk";

const queue = new WorkflowQueue("task_queue", { workerConcurrency: 5 });

async function fetchData() {
  return await fetch("https://api.example.com").then(r => r.json());
}

async function myWorkflowFn(task: string) {
  const data = await DBOS.runStep(fetchData, {
    name: "fetchData",
    retriesAllowed: true,
    maxAttempts: 10,
    intervalSeconds: 1,
    backoffRate: 2,
  });
  await DBOS.setEvent("status", "done");
  return data;
}
const myWorkflow = DBOS.registerWorkflow(myWorkflowFn);

async function main() {
  DBOS.setConfig({
    name: "my-app",
    systemDatabaseUrl: process.env.DBOS_SYSTEM_DATABASE_URL,
  });
  await DBOS.launch(); // semua queue sudah dibuat sebelum baris ini
  const handle = await DBOS.startWorkflow(myWorkflow, { queueName: queue.name })("task-1");
  console.log(await handle.getResult());
}
main().catch(e => { console.error(e); process.exitCode = 1; });
```

```typescript
import { DBOSClient } from "@dbos-inc/dbos-sdk";

const client = await DBOSClient.create({
  systemDatabaseUrl: process.env.DBOS_SYSTEM_DATABASE_URL,
});
const status = await client.getEvent<string>(workflowID, "status");
const handle = client.retrieveWorkflow<string>(workflowID);
console.log(await handle.getResult());
await client.destroy();
```

## Aturan kerja (determinisme)

- Workflow **harus deterministik**: jangan `Date.now()`, `Math.random()`, `fetch`, atau I/O langsung di body workflow — bungkus di step.
- Jangan memanggil/memulai/meng-enqueue workflow dari dalam step; step hanya untuk operasi eksternal.
- Jangan mengubah global variable dari workflow atau step.
- Step paralel harus dimulai dalam urutan deterministik; `Promise.all` atas step boleh selama urutannya tetap.
- Input/output step harus bisa di-serialize ke JSON.
- Step retry bisa mengulang efek eksternal: pakai idempotency key di sisi provider + transaksi aplikasi;
  workflow ID saja **tidak** menjamin kartu hanya ditagih sekali.
- `resumeWorkflow`/`forkWorkflow`/reset database menyentuh data nyata — butuh target dan izin eksplisit.

## Jebakan

- **Queue dibuat setelah `launch()`** → tidak terdaftar; buat `WorkflowQueue` di level modul sebelum launch.
- **`registerWorkflow` dipanggil di dalam fungsi** → workflow ganda/ID tidak stabil; daftarkan sekali di module scope.
- **`DBOS.getEvent` timeout default 60 dtk** dan mengembalikan `null` bila event belum ada — bedakan "belum ada" dari "gagal".
- **Step mengembalikan `undefined`/non-JSON** → checkpoint tidak bisa dipulihkan.
- **Test tanpa `shutdown()`** → koneksi Postgres menggantung dan suite berikutnya melihat state lama.
- **Versi SDK**: contoh di `references/` adalah sketsa per versi; cek signature terhadap versi terpasang sebelum mengandalkan patch/migrasi.

## Rujukan

- references/_sections.md
- references/advanced-patching.md
- references/advanced-versioning.md
- references/asli.md
- references/client-enqueue.md
- references/client-setup.md
- references/comm-events.md
- references/comm-messages.md
- references/comm-streaming.md
- references/lifecycle-config.md
- references/lifecycle-express.md
- references/pattern-classes.md
- references/pattern-debouncing.md
- references/pattern-idempotency.md
- references/pattern-scheduled.md
- references/pattern-sleep.md
- references/queue-basics.md
- references/queue-concurrency.md
- references/queue-deduplication.md
- references/queue-listening.md
- references/queue-partitioning.md
- references/queue-priority.md
- references/queue-rate-limiting.md
- references/step-basics.md
- references/step-retries.md
- references/step-transactions.md
- references/test-setup.md
- references/workflow-background.md
- references/workflow-constraints.md
- references/workflow-control.md
- references/workflow-determinism.md
- references/workflow-introspection.md
- references/workflow-timeout.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Untuk workflow: matikan proses di tengah step lalu `launch()` lagi; step yang sudah selesai tidak boleh dieksekusi ulang (cek log step).

## Sumber

- https://docs.dbos.dev/
- https://docs.dbos.dev/typescript/tutorials/queue-tutorial
- https://docs.dbos.dev/typescript/tutorials/step-tutorial
- https://github.com/dbos-inc/dbos-transact-ts
