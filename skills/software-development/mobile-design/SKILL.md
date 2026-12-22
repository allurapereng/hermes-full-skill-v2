---
name: mobile-design
description: 'Use when designing or reviewing mobile touch UI.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [mobile, ios, android, touch, performance, accessibility, react-native]
triggers: ["mobile UI review", "touch target", "mobile design iOS Android", "FlatList performance", "mobile accessibility"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Mobile Design — sentuh dulu, desktop kemudian

Mobile bukan desktop yang diperkecil. Skill ini mencegah pola pikir desktop, default AI, dan asumsi
berbahaya: target sentuh, jangkauan jempol, daftar panjang, penyimpanan aman, dan batas platform.

## When to use

- Merancang/meninjau layar mobile (React Native, Flutter, native iOS/Android) untuk target sentuh, navigasi, performa.
- Daftar panjang, layar offline, penyimpanan token, atau animasi yang tersendat perlu diaudit.
- Menentukan apa yang disatukan vs dibedakan antara iOS dan Android.
- Review pra-rilis: checklist rilis mobile dan bukti pengujian perangkat.

- Bukan untuk: desain web responsif murni tanpa sentuhan (`frontend-patterns`, template `design/`);
  backend API mobile (`backend-patterns`); pemilihan framework dari nol tanpa kode; mengklaim lolos
  aksesibilitas tanpa uji screen reader/perangkat.

## Aturan inti (ambang)

1. **Target sentuh**: 44pt iOS, 48dp Android (logical units, bukan piksel fisik).
2. **Fitts**: CTA utama di thumb zone; aksi destruktif dijauhkan; tidak ada asumsi hover.
3. **Daftar**: `FlatList`/`FlashList`/`ListView.builder` untuk daftar panjang; `ScrollView` hanya untuk konten pendek.
4. **Key**: `keyExtractor` pakai ID stabil — indeks menyebabkan bug saat reorder.
5. **Animasi** di native driver/GPU, bukan JS thread.
6. **Token** di SecureStore/Keychain — bukan AsyncStorage; tidak ada secret tertanam di aplikasi.
7. **TLS** verifikasi aktif; pinning hanya bila model ancaman terkelola.
8. **Log** sensitif dihapus di rilis; `console.log` memblokir JS thread.
9. **Offline**: tangani kegagalan jaringan, retry, dan state kosong/error eksplisit.

## Peta unify vs diverge

```
UNIFY                          DIVERGE
business logic, data model     navigation behavior (edge swipe vs system back)
API contract, validation       gestures, icons (SF Symbols vs Material)
error semantics                typography, pickers/dialogs
```

| Elemen | iOS | Android |
|---|---|---|
| Font | SF Pro | Roboto |
| Sentuh minimum | 44pt | 48dp |
| Kembali | edge swipe | system back |
| Sheet | bottom sheet | dialog/sheet |

## Perintah nyata

```bash
cd <proyek-mobile>
python3 /root/.hermes/skills/software-development/mobile-design/scripts/mobile_audit.py . --json
python3 /root/.hermes/skills/software-development/mobile-design/scripts/mobile_audit.py . --help
python3 /root/.hermes/skills/software-development/mobile-design/scripts/test_mobile_audit_review.py
```

```tsx
const Row = React.memo(({ item }) => (
  <View><Text>{item.title}</Text></View>
));
const renderItem = useCallback(({ item }) => <Row item={item} />, []);
<FlatList
  data={items}
  renderItem={renderItem}
  keyExtractor={(i) => i.id}
  getItemLayout={(_, i) => ({ length: ITEM_HEIGHT, offset: ITEM_HEIGHT * i, index: i })}
/>
```

```dart
class Item extends StatelessWidget {
  const Item({super.key});
  @override
  Widget build(BuildContext context) => const Text('Static');
}
```

## Jebakan

- **`mobile_audit.py` bukan gerbang rilis**: read-only, advisory, tidak mengimpor proyek, `compliant` selalu
  null; exit 2 = inspeksi tidak lengkap atau tidak ada sumber mobile terdeteksi.
- Pola statis bisa cocok di komentar atau melewatkan perilaku lintas berkas — validasi sebelum edit.
- **Scan statis tidak mengukur** target sentuh nyata, kontras, frame rate, baterai, navigasi platform, atau
  secure storage; harus uji perangkat/profiler.
- **ScrollView untuk daftar panjang** → memori meledak.
- **Memoization menyeluruh** menambah kompleksitas tanpa bukti; profil dulu, optimalkan yang terbukti.
- **Gesture-only action** mengucilkan pengguna; sediakan tombol fallback.
- **Expo OTA** dibatasi kompatibilitas runtime dan kebijakan toko — bukan izin melewati review.
- Jangan mengganti stack yang ada tanpa permintaan; flaky/inkonsisten = pertahankan konvensi proyek.

## Verifikasi

- `mobile_audit.py . --json` → JSON valid; exit 0 (atau catat exit 2 sebagai cakupan tidak lengkap).
- Rekam hasil: platform, target sentuh (logical), uji offline, secure storage, daftar, log, perangkat low-end.
- Jalankan audit 2× pada pohon yang sama → temuan sama.
- Uji negatif: proyek tanpa file mobile harus exit 2, bukan "lulus".
- Klaim selesai hanya setelah output alat dan pengujian perangkat nyata dicatat.

## Sumber

- https://developer.apple.com/design/human-interface-guidelines/accessibility
- https://m3.material.io/foundations/accessible-design/overview
- https://reactnative.dev/docs/optimizing-flatlist-configuration
- https://developer.android.com/guide/topics/ui/accessibility/apps
