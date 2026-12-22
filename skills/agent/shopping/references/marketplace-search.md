# Marketplace Search

## Marketplace Search

### Product shape

```json
{
  "listing_id": "Marketplace listing id",
  "title": "listing title",
  "location": "city, state location of the listing",
  "price": "$49.00",
  "condition": "condition of the item, e.g., Used (good)",
  "description": "listing description",
  "product_url": "listing URL",
  "image_url": "direct image URL"
}
```

### Search

```sh
MARKETPLACE_RESULTS_JSON=$(mktemp "${TMPDIR:-/tmp}/facebook-marketplace-search.XXXXXX")

facebook-cli marketplace search \
  --query "<natural language item query>" \
  --limit <N> \
  > "$MARKETPLACE_RESULTS_JSON"
```

With location or local pickup filters:

```sh
facebook-cli marketplace search \
  --query "<item>" \
  --max-price <dollars> \
  --latitude <lat> \
  --longitude="<lng>" \
  --radius-in-miles <miles> \
  --delivery-method local_pickup_only \
  --limit <N> \
  > "$MARKETPLACE_RESULTS_JSON"
```

### Listing details

Fetch full details and seller trust signals with `facebook-cli marketplace listing details --listing-id <listing_id>` and `facebook-cli marketplace seller-info --listing-id <listing_id>`. Search results carry only `seller_id` (no seller name), so `seller-info` is how you surface the seller's name, rating, and review count. See `references/backends.md` for the full flag set and pagination.

### Pasted listing links

When the message contains a Marketplace item or share link, do not open it in the browser: those pages sit behind a login wall. Use the facebook-cli to fetch the listing instead: `facebook-cli marketplace listing details --url '<pasted link>'` for item links (needs no linked account), or `facebook-cli link-sharing decode-url --url '<pasted link>'` first for share links (needs a linked account), then pass the decoded item link to `details --url`. Then search similars from the title and description and resolve them with `shopping.resolve_results`.

### Widget

The `shopping_results` widget can be used to surface Marketplace listings in a detailed list-view component. Create it only once every product search for the request has finished, never as an early look at whichever source returned first.

```json
{
  "result_paths": ["<MARKETPLACE_RESULTS_JSON>"],
  "selected_ids": ["listing-id-1", "listing-id-2"]
}
```

Then call `widget.create` with the `path` returned by `shopping.resolve_results`:

```json
{
  "kind": "shopping_results",
  "present_now": true,
  "data": {
    "path": "<path returned by shopping.resolve_results>"
  }
```

