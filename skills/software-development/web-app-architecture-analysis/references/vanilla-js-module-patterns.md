# Vanilla JS Module Patterns in Zero-Build Apps

## ES Module Entry Points

```html
<!-- Inline bootstrap (common in zero-build) -->
<script type="module">
  import { initApp } from './js/app.js'
  import { loadMenu } from './js/dashboard.js'
  // ... other imports
  initApp()
</script>

<!-- Or direct module script -->
<script type="module" src="./js/app.js"></script>
```

## Module Categories & Patterns

### 1. App Bootstrap (`app.js`, `main.js`)
```javascript
// Global state
let session = null
let currentHeaders = []
let currentRows = []
let menuDataCache = {}

// Auth init
supabase.auth.onAuthStateChange((event, session) => { ... })

// Routing
window.loadMenu = async (menu) => { ... }

// API helpers
async function callGASGet(action, params) { ... }
async function callGASPost(action, payload) { ... }

// UI helpers
function showToast(msg, type) { ... }
function bukaWa(nomor, pesan) { ... }
async function compressImageFile(file) { ... }

// Export for other modules
export { loadMenu, session, currentHeaders, ... }
```

### 2. Feature Modules (`js/<feature>.js`)
```javascript
// State
let rawFeatureData = []
let selectedRow = null

// Main render
function renderFeatureCustom(data) {
  rawFeatureData = data.rows || []
  // ... build HTML string with template literals
  document.getElementById('main-content').innerHTML = html
  filterDataFeature()
}

// Filter/Search
function filterDataFeature() { ... }

// Detail modal
function showDetailFeature(id) { ... }
function tutupDetailFeature() { ... }

// CRUD
async function loadFeatureView() { ... }
async function bukaModalForm() { ... }
async function submitForm() { ... }
async function hapusData() { ... }

// Export
window.loadFeatureView = loadFeatureView
window.renderFeatureCustom = renderFeatureCustom
```

### 3. Utility Modules (`js/utils/*.js` or inline)
```javascript
// Date formatting
function formatFullDateTime(dateInput, idStr) { ... }

// Number formatting
function formatRupiah(num) { return 'Rp ' + num.toLocaleString('id-ID') }

// Image compression
async function compressImageFile(file, maxWidth = 800, quality = 0.7) { ... }

// QRIS generation (EMV CRC16)
function calculateCRC16(str) { ... }
function generateDynamicQRIS(staticQris, nominal) { ... }

// PDF generation (html2pdf)
function cetakPDF() { ... }
```

### 4. Template Modules (`js/<feature>_templates.js`)
```javascript
const TEMPLATE_LIST = [ ... ]

function getTemplateKey(input) { ... }

function renderTemplateBody(type, data) {
  switch(type) {
    case 'TYPE_A': return { judul: '...', isi: `<p>...</p>` }
    case 'TYPE_B': return { judul: '...', isi: `<p>...</p>` }
    default: return { judul: 'DEFAULT', isi: `<p>...</p>` }
  }
}

window.renderExtraFields = function(selectedType, existingVal) { ... }
```

## Global Namespace Pollution Pattern

**Zero-build apps typically use `window.` for cross-module communication:**

```javascript
// In app.js
window.session = session
window.currentHeaders = currentHeaders
window.loadMenu = loadMenu
window.showToast = showToast
window.bukaWa = bukaWa

// In feature modules - READ globals
let isRT = window.session?.role === 'RT'
let headers = window.currentHeaders

// In feature modules - WRITE globals
window.rawFeatureData = data.rows
window.selectedFeatureRow = row
```

## Dynamic Loading Pattern

```javascript
// Load module on demand
async function loadModule(name) {
  if (window[name + 'Loaded']) return
  await import(`./js/${name}.js`)
  window[name + 'Loaded'] = true
}

// Usage
await loadModule('warga')
loadWargaView()
```

## Common Anti-Patterns in Zero-Build

| Pattern | Issue | Better Approach |
|---------|-------|-----------------|
| `var` instead of `const/let` | Hoisting bugs | Use `const`/`let` |
| No `export` / all `window.` | Global pollution, no tree-shaking | Use ES modules + `export` |
| Inline event handlers `onclick="fn()"` | CSP violations, hard to debug | `element.addEventListener()` |
| Massive HTML strings in JS | Unmaintainable, XSS risk | Template literals + DOMPurify |
| No error boundaries | One crash kills app | `try/catch` in each handler |
| Direct `innerHTML` with user data | XSS | `textContent` or sanitize |
| No module cache busting | Stale code on deploy | `?v=hash` or `importmap` |

## Detection Heuristics for Analysis

```python
# When analyzing a zero-build app, search for:
patterns = {
    'entry_point': r'<script type="module" src=[\'"]([^\'"]+)[\'"]',
    'inline_bootstrap': r'<script type="module">[\s\S]*?import.*from',
    'global_exports': r'window\.(\w+)\s*=',
    'global_reads': r'window\.(\w+)',
    'dynamic_import': r'import\([\'"`]([^\'"`]+)[\'"`]\)',
    'supabase_init': r'createClient\([\'"`]([^\'"`]+)[\'"]',
    'storage_bucket': r'storage\.from\([\'"`]([^\'"`]+)[\'"]',
    'realtime_channel': r'\.channel\([\'"`]([^\'"`]+)[\'"]',
    'edge_function': r'\.functions\.invoke\([\'"`]([^\'"`]+)[\'"]',
}
```