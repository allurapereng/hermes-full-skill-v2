# Platform

Makepad dikompilasi native per platform (tanpa interpreter runtime). Kode khusus platform ada di
`platform/src/os/`.

| Platform | Backend | Modul |
|---|---|---|
| macOS | Metal | `apple/metal_*.rs`, `apple/cocoa_*.rs` |
| iOS | Metal | `apple/metal_*.rs`, `apple/ios_*.rs` |
| Windows | D3D11 | `mswindows/d3d11_*.rs`, `mswindows/win32_*.rs` |
| Linux | OpenGL | `linux/opengl_*.rs`, `linux/x11*.rs`, `linux/wayland*.rs` |
| Web | WebGL2 | `web/*.rs`, `web_browser/*.rs` |
| Android | OpenGL ES | `android/*.rs` |
| OpenHarmony | OHOS | `open_harmony/*.rs` |
| OpenXR | VR/AR | `open_xr/*.rs` |

## Deteksi

```rust
match cx.os_type() {
    OsType::Macos => { /* khusus macOS */ }
    OsType::Web(_) => { /* khusus web */ }
    _ => {}
}
```

`OsType`: `Unknown`, `Windows`, `Macos`, `Linux { custom_window_chrome }`, `Ios`,
`Android(params)`, `OpenHarmony`, `Web(params)`, `OpenXR`.

Waktu kompilasi: `#[cfg(target_os = "macos")]`, `#[cfg(target_arch = "wasm32")]`.

```rust
impl Cx {
    pub fn os_type(&self) -> OsType;
    pub fn gpu_info(&self) -> &GpuInfo;
    pub fn xr_capabilities(&self) -> &XrCapabilities;
    pub fn cpu_cores(&self) -> usize;
}
```

## Fitur per keluarga

- Desktop: kelola jendela, dialog berkas, menu sistem, drag-and-drop, banyak monitor.
- Mobile: sentuh, keyboard virtual, orientasi, siklus hidup foreground/background.
- Web: integrasi DOM, event browser, local storage, HTTP.

## Entry point

```rust
app_main!(App);

impl LiveRegister for App {
    fn live_register(cx: &mut Cx) { crate::makepad_widgets::live_design(cx); }
}

impl AppMain for App {
    fn handle_event(&mut self, cx: &mut Cx, event: &Event) {
        self.ui.handle_event(cx, event, &mut Scope::empty());
    }
}
```

## Jebakan

- Waktu kompilasi shader dan backend yang didukung bergantung revisi; periksa implementasi backend
  yang dipin, jangan mengasumsikan semua shader dikompilasi saat build.
- `OsType::Linux` membawa field; pola `OsType::Linux{..}` agar tidak patah.
- Kode khusus web tidak bisa memakai API desktop tanpa `cfg`; sebaliknya juga.
- `GpuInfo`/`XrCapabilities` bisa kosong di perangkat tanpa dukungan — cek sebelum memakai.
