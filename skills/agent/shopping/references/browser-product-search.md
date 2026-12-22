# Browser Product Search

## Browser Product Search

### Search

Call `browser.spawn_task` with a complete search brief:

```json
{
  "task": "<what the user asked to find, in their words>. Find real purchasable products online for: <user request>. Preserve these requirements: <constraints>. Unless instructed otherwise, default to searching a maximum of 3 merchant sites and a maximum of 10 products in total - prefer to limit searching to the minimum amount necessary to provide a high-quality and seller-diverse response (e.g. if searching 2 merchant sites gives you enough high quality products, stop there). Return a concise shortlist with product name, merchant, price, availability, product URL, and why each product matches. Also populate browser_hand_off.product_results with every shortlisted product. Ensure that each URL is a dedicated product page, not a search page. For image_url, identify the primary rendered product image; inspect its src, srcset, lazy-load attributes, or element HTML, resolve relative URLs against the product-page URL, and include only a direct absolute HTTPS image URL. Omit products whose primary image cannot be verified or resolves to a blob/data URL, placeholder, logo, or tracking pixel. Use price for the regular/list price, or the current price when there is no sale. Include sale_price only when the page explicitly shows an actual sale with a distinct discounted price. Set availability to in_stock only when the product page indicates it can be added to cart or purchased. This is product discovery only: do not purchase, enter checkout, add items to cart, or request payment/shipping details. If the user asked to buy, order, purchase, or check out, ask them to choose or confirm one product before any separate checkout handoff."
}
```

Ensure the search brief is complete and self-contained: the browser task cannot see this conversation and receives no information about the user or their request beyond what you put in `task`.

Parallel browser tasks are for distinct discovery angles that improve coverage; follow-up refinements stay within the browser task already pursuing that angle.

Never surface product details (price, availability, product page URLs) from `browser.search` results to the user. They are unreliable. Always use `browser.spawn_task` for product search and fetching product details.

Call `browser.open` on all product URLs returned from the browser product search and filter out any products where the URL isn't a dedicated product page with in-stock availability.

### Product shape

Browser product searches finish asynchronously. When the completion arrives, use the structured
`completion_result.product_results` object rather than reconstructing products from the prose
report. It has this shape:

```json
{
  "version": 1,
  "kind": "browser_product_search_results",
  "count": 2,
  "products": [
    {
      "result_id": "browser:<stable URL hash>",
      "name": "Product name",
      "url": "https://merchant.example/product",
      "image_url": "https://merchant.example/product.jpg",
      "availability": "in_stock",
      "brand": "Merchant or brand",
      "price": "$49.00"
    }
  ]
}
```

Do not copy fields out of the prose report or invent a missing image URL.

### Widget

The `shopping_results` widget can surface verified browser products using the generic catalog card
layout. Browser cards deliberately use `type: "browser"`, omit `product_id`, and disable agentic
checkout.

Write `completion_result.product_results` verbatim to a temporary JSON file. Select and rank
products by `result_id`, then resolve them into the presentation payload:

```json
{
  "result_paths": ["<browser completion_result.product_results JSON path>"],
  "selected_ids": [
    "browser:stable-url-hash-1",
    "browser:stable-url-hash-2"
  ]
}
```

Pass catalog or Marketplace result files in the same `result_paths` array when combining sources. Then call `widget.create` with the following payload:

```json
{
  "kind": "shopping_results",
  "present_now": true,
  "data": {
    "path": "<path returned by shopping.resolve_results>"
  }
```

If several browser tasks belong to one shopping request, aggregate their completed result files
by passing each file in one `shopping.resolve_results` call. The request's presentation comes
once every one of those tasks has finished, and carries the catalog and Marketplace files for the
same request alongside them. If not every task has completed, wait for automatic completion
delivery; do not poll. A single browser task may cover several retailers when aggregation would
otherwise be unnecessary overhead.

