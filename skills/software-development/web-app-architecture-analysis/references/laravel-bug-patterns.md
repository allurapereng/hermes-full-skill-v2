# Laravel + Inertia.js + React: Common Bug Patterns & Audit Checklist

## Overview

Patterns discovered during static analysis of a Laravel 13 + Inertia.js + React + TailwindCSS + SQLite POS application. These bugs caused real production issues: products not saving, delete crashing, stock unadjustable, categories requiring images.

---

## Bug Pattern Catalog

### 1. `basename(null)` PHP Crash (CRITICAL)

**Symptom:** Delete button crashes with 500 error, no error message shown to user.

**Root cause:** 
```php
// BUG — crashes when image is null
Storage::disk('local')->delete('public/products/'.basename($product->image));
```

**Fix:**
```php
// Guard against null
if ($product->image) {
    Storage::disk('local')->delete('public/products/'.basename($product->image));
}
```

**Detection:** Search for `basename(` in controller destroy/update methods. Check if the variable is nullable in the model migration (`->nullable()`).

---

### 2. Double-Update / Missing `else` in Controller

**Symptom:** Data saved twice, or second update overwrites first with stale data.

**Root cause:** `update()` method has an `if (image)` block that updates AND a fallthrough block that also updates:
```php
if ($request->file('image')) {
    $product->update([...fields with image...]);
    return redirect(); // Has return — safe
}
// BUT this block runs ALWAYS (no else):
$product->update([...fields without image...]); // DOUBLE UPDATE
```

**Fix:** Add `else` or use early return consistently:
```php
if ($request->file('image')) {
    // handle image + update
    $product->update([...all fields...]);
} else {
    // update without image
    $product->update([...all fields...]);
}
```

**Detection:** Search for `$request->file(` in controllers. Check if the if-block has a `return` and the else-block is missing.

---

### 3. Missing Fields in `update()` vs `store()`

**Symptom:** Fields set during creation disappear after editing.

**Root cause:** `store()` saves `min_stock`, `max_stock`, `tax_type`, `tax_rate` but `update()` only saves the basic fields:
```php
// store() has: stock, min_stock, max_stock, tax_type, tax_rate
// update() has: barcode, sku, title, description, category_id, buy_price, sell_price
// MISSING: stock, min_stock, max_stock, tax_type, tax_rate
```

**Fix:** Ensure `update()` includes ALL fields from `store()` that should be editable:
```php
$product->update([
    'barcode' => $request->barcode,
    // ... all fields ...
    'min_stock' => $request->min_stock ?? $product->min_stock,
    'max_stock' => $request->max_stock ?? $product->max_stock,
    'tax_type' => $taxType ?? $product->tax_type,
    'tax_rate' => $taxRate ?? $product->tax_rate,
]);
```

**Detection:** Diff `store()` validation rules against `update()` validation rules. Diff `create()` fields against `update()` fields.

---

### 4. Required Image on Non-Essential Entities

**Symptom:** Can't create category without uploading an image.

**Root cause:**
```php
'image' => 'required|image|mimes:jpeg,jpg,png|max:2048'
```

**Fix:** Make image optional:
```php
'image' => 'nullable|image|mimes:jpeg,jpg,png|max:2048'
```

**Detection:** Search for `'image' => 'required|image'` in validation rules. Question whether image is truly required for the entity.

---

### 5. Frontend Missing Fields vs Backend Validation

**Symptom:** Form submits but backend rejects with validation errors for fields not shown in UI.

**Root cause:** React form (`useForm`) only tracks basic fields but backend validates `min_stock`, `max_stock`, `tax_type`, `tax_rate`.

**Fix:** Either:
- Add all validated fields to the React form
- OR make backend validation `nullable` for optional fields

**Detection:** Compare `useForm({...})` initial state in JSX against `$request->validate([...])` in controller.

---

### 6. Route Missing for Frontend Feature

**Symptom:** Frontend component calls `route('products.adjustStock', id)` but gets 404.

**Root cause:** New frontend feature (stock adjustment panel) requires a backend route that was never registered.

**Fix:** Add route BEFORE the `Route::resource()` declaration:
```php
Route::post('/products/{product}/adjust-stock', [ProductController::class, 'adjustStock'])
    ->name('products.adjustStock')
    ->middleware(['auth']);
```

**Detection:** Search for `route(` calls in JSX files. Cross-reference against `routes/web.php`.

---

### 7. Route Name Collision: Custom Route After `Route::resource()`

**Symptom:** `route('products.adjustStock', id)` returns 404 or wrong route.

**Root cause:** Custom route defined AFTER `Route::resource('products', ...)` gets shadowed by the resource's catch-all patterns.

**Fix:** Always register custom routes BEFORE the resource:
```php
// CORRECT — custom route first
Route::post('products/{product}/adjust-stock', [ProductController::class, 'adjustStock'])
    ->name('products.adjustStock');
Route::resource('products', ProductController::class)
    ->middlewareFor(...);

// WRONG — resource first, custom route shadowed
Route::resource('products', ProductController::class);
Route::post('products/{product}/adjust-stock', ...); // may not match
```

**Detection:** In `routes/web.php`, check if any custom action route appears after its corresponding `Route::resource()`.

---

### 8. Stock Mutation Integration: Reuse Existing Service, Don't Reinvent

**Symptom:** New stock adjustment endpoint writes raw `StockMutation::create()` without using the app's existing `StockMutationService`, missing audit trail or inconsistent field names.

**Root cause:** Developer adds a quick `adjustStock()` method that manually creates a `StockMutation` record, but the app already has a mature `StockMutationService` with methods like `recordInitialStock()`, `recordStockOpnameAdjustment()`, etc. that handle audit logging automatically.

**Fix:** Two approaches depending on needs:
- **Quick path (manual):** Create the `StockMutation` record manually AND call `AuditLogService::log()` explicitly with before/after/difference. Use correct field names from the existing model (`stock_before`, `stock_after`, `mutation_type`, `reference_type`, `reference_id`, `created_by`).
- **Best path (service):** Add a method to `StockMutationService` like `recordManualAdjustment()` that follows the same pattern as existing methods.

**Field reference for `StockMutation` model (from this codebase):**
```php
'product_id', 'warehouse_id', 'reference_type', 'reference_id',
'mutation_type', // 'in', 'out', 'adjustment'
'qty', 'stock_before', 'stock_after', 'notes', 'created_by'
```

**Detection:** Search for `StockMutation::create` in controllers. If it exists outside of `StockMutationService`, check if the service has a method that should be used instead. Verify `AuditLogService::log()` is called with proper before/after payloads.

---

## Laravel Audit Checklist

When auditing a Laravel + Inertia.js codebase, check:

- [ ] All `destroy()` methods guard against nullable image fields
- [ ] All `update()` methods have `else` blocks or consistent early returns
- [ ] `store()` and `update()` validation rules are symmetric (or intentionally different)
- [ ] `create()` and `edit()` forms expose all fields the backend expects
- [ ] All `route()` calls in JSX have corresponding routes in `web.php`
- [ ] No `required` validation on image fields for non-essential entities
- [ ] `useForm` initial state matches all validated fields
- [ ] `basename()`, `dirname()`, `pathinfo()` calls are guarded against null
- [ ] Stock adjustment logic uses existing `StockMutationService` instead of raw queries
- [ ] `$fillable` and `$casts` in Models match migration columns
- [ ] `.env` variables are not hardcoded in controllers (use `config()` or `Setting::get()`)
- [ ] Custom routes defined BEFORE `Route::resource()` to avoid shadowing
- [ ] New stock mutation code reuses existing service patterns + audit logging

---

## APK to Source Code Extraction Workflow

When the source code comes inside an APK:

```bash
# 1. Extract APK (it's a ZIP)
unzip app.apk -d apk-raw/

# 2. Decode resources + manifest
apktool d app.apk -o apktool-decoded/

# 3. Decompile Java/Kotlin to readable source
jadx --no-res --no-debug-info app.apk -d jadx-decompiled/

# 4. Find the actual web app source (often in assets/ or raw/)
find apk-raw/ -name "*.php" -o -name "*.jsx" -o -name "composer.json"

# 5. Clean up after analysis
rm -rf apk-raw/ apktool-decoded/ jadx-decompiled/ app.apk
```

**Pitfall:** APK analysis tools (apktool 24MB, jadx 122MB) + APK itself can consume 1GB+. Clean up immediately after analysis.

**Pitfall:** `apktool` Linux wrapper script from GitHub may fail; download the JAR directly and use `java -jar`.