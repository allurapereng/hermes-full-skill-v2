# Queue Storage — rust

Paket `azure_storage_queue`. Rust tidak punya `DefaultAzureCredential`: `DeveloperToolsCredential`
untuk dev lokal, `ManagedIdentityCredential` untuk produksi. Jangan pernah hardcode kredensial.

```bash
cargo add azure_storage_queue azure_identity azure_core tokio    # selalu lewat cargo add
```
```rust
use azure_core::http::Url;
use azure_identity::DeveloperToolsCredential;
use azure_storage_queue::{models::QueueMessage, QueueServiceClient};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let credential = DeveloperToolsCredential::new(None)?;   // produksi: ManagedIdentityCredential
    let service_url = Url::parse("https://<account>.queue.core.windows.net/")?;
    let service = QueueServiceClient::new(service_url, Some(credential), None)?;
    let queue = service.queue_client("<queue_name>")?;      // QueueClient selalu turunan

    queue.send_message(QueueMessage { message_text: Some("hello".into()) }.try_into()?, None).await?;
    Ok(())
}
```

Terima + hapus (pakai `message_id` + `pop_receipt`):

```rust
let msgs = queue.receive_messages(None).await?.into_model()?;
for msg in msgs.items.unwrap_or_default() {
    if let (Some(id), Some(rcpt)) = (&msg.message_id, &msg.pop_receipt) {
        queue.delete_message(id, rcpt, None).await?;
    }
}
queue.peek_messages(None).await?.into_model()?;    // intip tanpa menghapus
```

- RBAC: identity butuh role data queue (mis. *Storage Queue Data Contributor*); tanpa itu 403.
- Klien thread-safe → buat sekali, bagikan antar task.
- `AZURE_STORAGE_QUEUE_ENDPOINT` wajib untuk semua operasi.
- Hapus pesan hanya setelah diproses; pop receipt kedaluwarsa → terima ulang dulu.
- `into_model()` mengubah response jadi model; `try_into()` dari `QueueMessage` saat kirim.
