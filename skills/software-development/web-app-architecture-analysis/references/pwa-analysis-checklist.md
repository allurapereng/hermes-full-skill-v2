# PWA Analysis Checklist

## Manifest (`manifest.json` or `<link rel="manifest">`)
- [ ] `name` / `short_name` — App identity
- [ ] `start_url` — Entry point when launched from home screen
- [ ] `display` — `standalone` | `minimal-ui` | `fullscreen` | `browser`
- [ ] `background_color` — Splash screen color
- [ ] `theme_color` — Browser UI color
- [ ] `icons` array — Multiple sizes (72, 96, 128, 144, 152, 192, 384, 512)
- [ ] `screenshots` — For app store / install prompt
- [ ] `categories` — App category hints
- [ ] `shortcuts` — App shortcuts (jump to features)
- [ ] `prefer_related_applications` / `related_applications` — Native app fallback

## Service Worker
- [ ] Registration: `navigator.serviceWorker.register('/sw.js')`
- [ ] SW file fetched & readable (`/sw.js` or `/service-worker.js`)
- [ ] Cache strategy: `CacheFirst` | `NetworkFirst` | `StaleWhileRevalidate` | `NetworkOnly` | `CacheOnly`
- [ ] Precache manifest: `__WB_MANIFEST` or manual `cache.addAll([...])`
- [ ] Runtime caching rules (regex patterns for API, images, fonts)
- [ ] Offline fallback page (`/offline.html` or similar)
- [ ] Background sync: `registration.sync.register('tag')`
- [ ] Push notifications: `registration.pushManager.subscribe()`
- [ ] `clients.claim()` / `skipWaiting()` for immediate activation
- [ ] Update flow: `registration.update()` + `controllerchange` event

## Installability
- [ ] `beforeinstallprompt` event handled
- [ ] Custom install button UI (not just browser default)
- [ ] `appinstalled` event tracked
- [ ] Install criteria met: HTTPS, manifest, SW, icons, user engagement

## Offline Capability
- [ ] Core shell cached (HTML, CSS, JS, critical assets)
- [ ] API responses cached for offline read
- [ ] Form submissions queued for background sync
- [ ] IndexedDB / localStorage for local data persistence
- [ ] Conflict resolution strategy for sync

## Performance
- [ ] Lighthouse PWA score > 90
- [ ] First Contentful Paint < 1.8s
- [ ] Time to Interactive < 3.9s
- [ ] Total JS < 170KB gzipped (or code-split)
- [ ] Critical CSS inlined
- [ ] Fonts preloaded / `font-display: swap`

## Mobile UX
- [ ] Viewport meta: `width=device-width, initial-scale=1`
- [ ] Touch targets ≥ 48x48dp
- [ ] No horizontal scroll
- [ ] Safe area insets (notch/Dynamic Island): `env(safe-area-inset-*)`
- [ ] Back button handling (Android) — `history.pushState` + `popstate`
- [ ] Pull-to-refresh disabled or custom implementation

## Security
- [ ] HTTPS only (SW requires secure context)
- [ ] CSP headers allow SW + manifest
- [ ] No mixed content
- [ ] SW scope limited to app origin

## Testing Checklist
- [ ] Install on Android (Chrome) — verify standalone mode
- [ ] Install on iOS (Safari) — verify "Add to Home Screen"
- [ ] Offline: disable network, navigate app — core features work
- [ ] Update: deploy new version, reopen — SW updates correctly
- [ ] Uninstall/reinstall — data persistence verified