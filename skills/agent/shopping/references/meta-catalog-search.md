# Meta Catalog Search

## Meta Catalog Search

### Product Shape

```json
{
  "rank": 1,
  "product_id": "Meta catalog product id",
  "url": "product page URL",
  "name": "product title",
  "brand": "brand or merchant name",
  "price": "$49.00",
  "sale_price": "$39.00",
  "description": "product description",
  "image_url": "direct image URL",
  "color": "available or selected color",
  "material": "material when present",
  "pattern": "pattern when present",
  "size": "available or selected size",
  "gender": "gender/audience when present",
  "category": "category when present",
  "rating": "rating and review count when present",
  "is_agentic_checkout_creation_enabled": true,
  "is_agentic_checkout_completion_enabled": true
}
```

### Search

```sh
CATALOG_RESULTS_JSON=$(mktemp "${TMPDIR:-/tmp}/meta-catalog-search.XXXXXX")
meta-catalog-search --query "<q1>" --query "<q2>" -n <N> --out "$CATALOG_RESULTS_JSON"

# Preview the first 20 products
jq '.products[0:20]' "$CATALOG_RESULTS_JSON"

# Stream products
jq '.products[] | select((.sale_price // .price // "") | test("\\$[0-9]"))' "$CATALOG_RESULTS_JSON"

# Pick products under a budget
jq '
  [
    .products[]
    | select(.product_id != null and .url != null and .image_url != null)
    | select((.sale_price // .price // "") | test("^\\$[0-9]"))
    | select(((.sale_price // .price) | gsub("[^0-9.]"; "") | tonumber) <= 100)
  ][0:50]
' "$CATALOG_RESULTS_JSON"
```

When the current user message attaches an image and asks to shop a clear target, start with a direct image search using the uploaded image path from the prompt context:

```sh
CATALOG_RESULTS_JSON=$(mktemp "${TMPDIR:-/tmp}/meta-catalog-search.XXXXXX")
meta-catalog-search --image-path <uploaded_file_path> -n <N> --out "$CATALOG_RESULTS_JSON"
```

Do not use `--visual-query` instead of `--image-path` on the attaching turn. Use text or `--visual-query` only to complement direct image search, or when no uploaded image path is available.

`product_id` is what `shopping.resolve_results` takes in `selected_ids`, so keep it in every projection you make of these results. A narrowed preview that selects only display fields (`{name, brand, price, url}`) leaves you unable to cite anything you then talk about, and re-reading the file later costs an extra turn. When you narrow, keep `product_id` alongside whatever else you need:

```sh
jq -r '.products[] | [.product_id, .brand, .name, (.sale_price // .price), .size] | @tsv' "$CATALOG_RESULTS_JSON"
```

Constraint flags for the `meta-catalog-search` CLI:
- `--category` for a hard category constraint
- `--gender` for a hard gender/audience constraint. Whenever you know the intended wearer's gender, pass it as this flag on every search for that request, including later refinements — do **not** rely on gender words in `--query`, which only softly rank and let wrong-gender items leak in. The value must be exactly one of `male`, `female`, `unisex` — never pass the raw word from the query (e.g., `--gender woman` / `--gender mens` are wrong; use `--gender female` / `--gender male`). Map "man"/"men"/"men's"/"mens"/"for him"/"his"/"boys" → `male`, "woman"/"women"/"women's"/"womens"/"for her"/"hers"/"girls"/"ladies" → `female`, "unisex"/"gender-neutral" → `unisex`. Always lift the gender into `--gender` even in richly-detailed queries where it is one of many attributes (e.g., "Carhartt men's brown quilted shirt jacket" still needs `--gender male`). For a soft lean rather than a hard filter (e.g., "shoes, probably men's but open"), use `--prefer-gender` with the same value set instead.
- `--brand` for any **brand or retailer** the user names — a maker/label (KitchenAid, Dyson, Bose) OR an online store to shop from (Etsy, Wayfair, Target, Best Buy). It matches the name AND the store's website, and by default the tool resolves and ranks that brand/retailer's own store first, backfilling with other sellers below — so you never need to look up or pass a domain for it. Set it whenever a brand or retailer is named, even for a specific product or model line (a named sneaker, bag, or gadget): the `--query` text is not a substitute for the flag. This is the correct flag for "from <store>" / "on <retailer>" queries. When the user names both a product brand AND a store to shop it from, pass the product brand and the store as separate `--brand` values (or `--brand <brand> --domain <store>`). Also include the brand name in your `--query` text.
- `--domain` for a specific **website domain** only — matched on the product URL, not brand names. Accepts `wayfair.com` or bare `wayfair`. Use it only to hard-restrict to a site the user explicitly calls out ("only from wayfair.com", "search on <site>"), or to override which site to shop when it differs from the item's brand. An explicit `--domain` takes precedence over the brand's own store. When the user names both a brand and a separate site to shop it on, set both `--brand` and `--domain`.
- `--seller-type` — `direct` (default) biases toward first-party brand/retailer listings; `secondhand` biases toward third-party marketplace/resale listings. Whenever the request is secondhand — the words secondhand, used, pre-owned, vintage, thrifted, or refurbished — set `--seller-type secondhand` and still put the brand in `--brand`: the user wants resale listings, not the brand's new-goods store.
- `--currency` with `--min-price` / `--max-price` (values in cents) for budget limits
- `--color`, `--material`, `--style`, `--prefer-brand`, `--prefer-gender` for soft preferences

Before you search, think carefully about the constraints in the request and route each one to its structured flag — the free-text `--query` is never a substitute for a flag. Pay particular attention to the brand and store/retailer constraints: a request may name a brand, a store or retailer, both, or neither. Always use `--brand` whenever a brand or retailer is named and it makes sense to scope by it. When the request names both a brand and a store, they are two independent constraints and BOTH must be captured — scoping to the store never releases you from also scoping to the brand, and scoping to the brand never releases you from the store. Enumerate every constraint the user stated (category, brand, store, price, gender, attributes) and apply each; don't let capturing one constraint cause you to drop another.

### Product details

During product selection, before purchase, or when the user asks, it can be beneficial to determine the variants available for a given product, such as different clothing sizes.

For a specific Meta catalog product returned by `meta-catalog-search`, retrieve its corresponding product variant data from the catalog with the following command:

```sh
shopping product-details --product-id "<product_id>"
```

Keep the response's runtime-authored `hatch_telemetry_context` unchanged for
the selected product and pass it whole to the checkout route as described by
the route reference. Never invent, edit, or reuse it for another product.

To confirm the size of a selected product, find that size in the size variant group and inspect its `product_ids`. Keep every non-size selected attribute (such as color) constant. Call `shopping product-details --product-id` for candidate IDs as needed and choose only a response whose `product.selected_variant_info` confirms both the requested size and the original non-size attributes. Treat an option with `is_available: false` as unavailable; never choose an arbitrary candidate when the attributes cannot be confirmed. Use the confirmed response's `product.id` for checkout, not the product ID from the `variant_groups`. If you select a product ID from the `variant_groups`, call `shopping product-details` for that variant product ID to confirm availability and checkout eligibility. Do not expose product IDs or this lookup process to the user.

### Widget

The `shopping_results` widget can be used to surface Meta catalog products in a detailed list-view component. Create it only once every product search for the request has finished, never as an early look at whichever source returned first. It's imperative to rank/order the products such that the top 5 are the highest quality (matching user constraints, from well-known merchants/websites).

```json
{
  "result_paths": ["<CATALOG_RESULTS_JSON>"],
  "selected_ids": ["product-id-1", "product-id-2"]
}
```

Call `widget.create` with the `path` returned by `shopping.resolve_results`:

```json
{
  "kind": "shopping_results",
  "present_now": true,
  "data": {
    "path": "<path returned by shopping.resolve_results>"
  }
```

