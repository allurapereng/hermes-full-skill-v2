---
name: e2e-testing
description: 'Use when Playwright E2E specs flake or need POM setup.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# e2e-testing

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/e2e-testing/SKILL.md` (sumber asli).

# E2E Testing Patterns

Comprehensive Playwright patterns for building stable, fast, and maintainable E2E test suites.

## Verify the Test Target

Run state-changing journeys only against an authorized sandbox with verified
identity, isolated storage, and synthetic accounts and data. Confirm the
effective origin and that payments, wallets, notifications, and similar
services are stubbed or isolated. A hostname or an environment variable alone
does not establish this. If the target or its dependencies cannot be verified,
stop before the mutation and use a local fixture instead.

## Test File Organization

```
tests/
├── e2e/
│   ├── auth/
│   │   ├── login.spec.ts
│   │   ├── logout.spec.ts
│   │   └── register.spec.ts
│   ├── features/
│   │   ├── browse.spec.ts
│   │   ├── search.spec.ts
│   │   └── create.spec.ts
│   └── api/
│       └── endpoints.spec.ts
├── fixtures/
│   ├── auth.ts
│   └── data.ts
└── playwright.config.ts
```

## Page Object Model (POM)

```typescript
import { Page, Locator } from '@playwright/test'

export class ItemsPage {
  readonly page: Page
  readonly searchInput: Locator
  readonly itemCards: Locator
  readonly createButton: Locator

  constructor(page: Page) {
    this.page = page
    this.searchInput = page.locator('[data-testid="search-input"]')
    this.itemCards = page.locator('[data-testid="item-card"]')
    this.createButton = page.locator('[data-testid="create-btn"]')
  }

  async goto() {
    await this.page.goto('/items')
    await this.page.waitForLoadState('networkidle')
  }

  async search(query: string) {
    await this.searchInput.fill(query)
    await this.page.waitForResponse(resp => resp.url().includes('/api/search'))
    await this.page.waitForLoadState('networkidle')
  }

  async getItemCount() {
    return await this.itemCards.count()
  }
}
```

## Test Structure

```typescript
import { test, expect } from '@playwright/test'
import { ItemsPage } from '../../pages/ItemsPage'

test.describe('Item Search', () => {
  let itemsPage: ItemsPage

  test.beforeEach(async ({ page }) => {
    itemsPage = new ItemsPage(page)
    await itemsPage.goto()
  })

  test('should search by keyword', async ({ page }) => {
    await itemsPage.search('test')

    const count = await itemsPage.getItemCount()
    expect(count).toBeGreaterThan(0)

    await expect(itemsPage.itemCards.first()).toContainText(/test/i)
  })

  test('should handle no results', async ({ page }) => {
    await itemsPage.search('xyznonexistent123')

    await expect(page.locator('[data-testid="no-results"]')).toBeVisible()
    expect(await itemsPage.getItemCount()).toBe(0)
  })
})
```

## Playwright Configuration

This example assumes the project's reviewed `dev:e2e` script starts a dedicated
loopback fixture with synthetic data and stubbed services.

```typescript
import { defineConfig, devices } from '@playwright/test'

const baseURL = 'http://127.0.0.1:3000'

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', { outputFolder: 'playwright-report' }],
    ['junit', { outputFile: 'playwright-results.xml' }],
    ['json', { outputFile: 'playwright-results.json' }]
  ],
  use: {
    baseURL,
    trace: 'off',
    screenshot: 'off',
    video: 'off',
    actionTimeout: 10000,
    navigationTimeout: 30000,
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'mobile-chrome', use: { ...devices['Pixel 5'] } },
  ],
  webServer: {
    command: 'npm run dev:e2e',
    url: baseURL,
    reuseExistingServer: false,
    timeout: 120000,
  },
})
```

## Flaky Test Patterns

### Quarantine

```typescript
test('flaky: complex search', async ({ page }) => {
  test.fixme(true, 'Flaky - Issue #123')
  // test code...
})

test('conditional skip', async ({ page }) => {
  test.skip(process.env.CI, 'Flaky in CI - Issue #123')
  // test code...
})
```

### Identify Flakiness

Use the project's reviewed test script backed by its installed, lockfile-pinned
Playwright. This example assumes `test:e2e` runs `playwright t

## When to Use

- Menulis atau menambah spec Playwright untuk alur login, search, CRUD (Page Object + fixture).
- Spec E2E flaky (timeout/race) dan perlu diagnosis, retry, atau karantina.
- Menyusun `playwright.config.ts`: retries CI, reporter html/junit/json, workers, trace.

- Bukan untuk: unit/component test (vitest/jest) atau uji manual UI; untuk uji API-only pakai tes kontrak, bukan browser.

## Alur kerja

1. Verifikasi target dulu (`## Verify the Test Target`): baseURL loopback/sandbox, data sintetis, layanan bayar/notif/wallet distub. Hostname atau env var saja bukan bukti isolasi.
2. Susun `tests/e2e/{auth,features,api}` + `tests/fixtures`; setiap halaman punya Page Object dengan locator `data-testid` dan `goto()` yang menunggu `networkidle`.
3. Tulis spec: `beforeEach` buka Page Object, aksi via method POM, assert dengan `expect(locator)`.
4. Jalankan 1 spec `--headed` dulu, lalu headless; `--trace on`/screenshot hanya saat debug.
5. Spec flaky: jalankan `--repeat-each=10`, isolasi langkah yang race, karantina (`test.fixme`) sambil catat tiket.

## Perintah nyata

```bash
npx playwright install --with-deps chromium
npx playwright test tests/e2e/features/browse.spec.ts --headed
npx playwright test --repeat-each=10 --grep "item search"
npx playwright test --reporter=line --trace on tests/e2e/auth/login.spec.ts
npx playwright show-report playwright-report
```

## Jebakan

- `waitForLoadState('networkidle')` bisa menggantung pada app dengan polling/websocket; tunggu respons spesifik via `waitForResponse`.
- `retries: 2` di CI menutupi bug race; jangan anggap suite lulus karena retry.
- Jangan arahkan journey yang mengubah state (bayar, daftar akun) ke produksi; fixture lokal dulu.
- Selector CSS/NTH-child rapuh; `data-testid` lebih stabil. `fullyParallel: true` bisa berebut data yang sama.

## Verifikasi

- Jalankan spec 2x berturut-turut; hasil harus identik. Untuk dugaan flaky pakai `--repeat-each=10`.
- Pastikan `playwright-results.json`/junit terbentuk dan jumlah test sama dengan yang diharapkan.
- Uji satu assertion yang sengaja dirusak: test harus gagal (bukan lolos diam-diam).

## Sumber

Sumber asli: `affaan-m/ECC` — `.agents/skills/e2e-testing/SKILL.md`

- https://playwright.dev/docs/test-configuration
- https://playwright.dev/docs/pom
- https://playwright.dev/docs/best-practices
- https://github.com/affaan-m/ECC
