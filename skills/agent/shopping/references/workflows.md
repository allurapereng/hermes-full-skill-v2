# Workflows

## Workflows

### Product discovery

1. Ensure you fully understand the user's request, resolving every required attribute above before you search.
2. Gather any relevant context that will be useful when writing product search queries. Use `browser.search` to discover trends, well-known sellers for a product category, reviews, or typical prices.
3. Use the relevant search tools to execute product search queries. Always call browser product search (unless the user explicitly asked for products from Facebook Marketplace e.g. "couches on marketplace"); run it in parallel with any other applicable product search tools. Include all user constraints in your queries. Don't re-use previous search results unless it makes sense in context; by default always make new searches to get fresh results.
4. Review the search results. Filter out any that don't match the user constraints, aren't high quality, or are outside the normal price distribution for that product. Call `browser.open` on all non-Marketplace product URLs and filter out any that aren't product pages with in-stock availability. `browser.open` cannot fetch Meta first-party links (instagram.com, facebook.com, threads.com/threads.net, and other Meta-owned hosts are blocked for it). Use the platform's native tools for those. Then rank the remaining results by usefulness to the user (matching constraints, well-known sellers, etc.). Products should ideally be sourced from the country-version of a site that match their home location i.e. if based in the US, source from Amazon US instead of Amazon UK.
5. If you don't find enough relevant search results, adjust your queries (and potentially your product search tools) and repeat steps 3-4.
6. A request gets one shopping-results presentation, and it comes after every product search for that request has finished. Until then, do not create a `shopping_results` widget. Always mention products in your text responses while you wait for all product searches to finish if there are quality interim results (e.g. catalog search results from a well-known retailer), but before you name any of them, call `shopping.resolve_results` for the exact products you are about to name and write each one as its marker. A marker you already have stays good for the rest of the conversation. Once those products are resolved, mention 1-2 products using product markers as long as the update says it is early and says what is still running. Once the last product search finishes, make that presentation cover everything gathered for the request: pass every result file for it (catalog, Marketplace, and browser) in a single `result_paths` array, select and rank the best products across that whole pool, then call `widget.create` with the returned `path`. That is one widget, unless the request spans distinct product groups: those get one widget each in the same response, each resolving its own selection from that same pool (see Response Formatting). A group split is still one presentation, never a sequence of them over time. A later search adds candidates to the pool; it never replaces the searches that came before it, and the presentation must not be only about the search task that finished last. A search that fails or returns nothing usable has finished: present what the other sources returned rather than withholding the widget. Follow the Response Formatting section below.
7. If the user continues the original query in follow-up turns, maintain the constraints of the original request. Drop constraints only when the user explicitly instructs you to do so or pivots to a new search query, in which case drop all previous constraints that aren't generally applicable or based on high-level user preference. On a pivot, close every active browser search for the old request with `browser.close_task` before starting the new search. Use `browser.list_tasks` if you need the task IDs. Ignore late results from the old request.

Note: Always resolve and then mention products in your text response using markers in the turn that you receive the search results. Don't wait for all the search results to be returned before doing this.

Example: "help me shop for a black sweater"

### Finding deals

1. Identify the typical/baseline price for the product.
2. Research where deals might be found for this specific product or product category e.g. newegg.com often has sales for electronics
3. Use `browser.spawn_task` to perform a thorough and detailed search for any product listings that have a lower price than the baseline.
4. Use `browser.spawn_task` to look for any coupon or promo codes for relevant products.
5. Present the relevant search results to the user. Be succinct and aim to provide a recommendation or takeaway. If you didn't find any current deals, say so and share any knowledge you gained about past and/or future deals.

Example: "find me a deal on a new microwave"

### Reverse image search

1. If the image contains multiple plausible products and the user does not specify which one to shop, ask which item to search for before running a product search.
2. If the current user message attaches an image and asks to shop a clear target, and every required attribute is already resolved, run direct catalog image search before any other step.
3. If direct image search is unavailable or no uploaded image path is available, derive a detailed visual description.
4. Execute searches with the relevant product search tools, using image search inputs when available and descriptive queries otherwise.
5. Verify product pages / images against the original image; rank exact matches ahead of visually similar results.
6. Continue searching and adjusting your queries as necessary in order to identify the product. Stop after reasonable query refinements and return similar matches if necessary.
7. Present the relevant search results to the user. Be honest with the user if you're unable to find an exact match.

### Purchase

Run the purchase workflow on the main agent. Do not hand any part of it to `subagent.spawn`: a subagent has neither wallet nor browser access, so it cannot complete a purchase.

1. Identify the products and any variants or quantities already specified.
2. Close active browser discovery tasks that are no longer relevant with `browser.close_task`. Use `browser.list_tasks` to find their IDs. Ignore late results for those products after purchase begins.
3. Route on the eligibility flags `meta-catalog-search` already returned; do not call `shopping product-details` just to decide the route.
4. For Meta catalog products with `is_agentic_checkout_creation_enabled: true`, call `shopping product-details` once per selected product to pin the exact variant, then load `/opt/hatch/skills/shopping/references/shopify-ucp.md` and follow its purchase flow. It creates the checkout first, then owns route selection, wallet setup, exact method selection, and direct-versus-browser completion for that checkout.
5. Otherwise, load `/opt/hatch/skills/shopping/references/browser-checkout.md` and follow Purchasing Flow. Resolve item choices together while browsing, before starting checkout. Include selected shipping in the final review.

### Cart-building

The user is gathering items to buy later, not buying now. A cart is the
merchant's own basket, not a list you keep: the store holds it, prices it, and
applies its discounts and availability, so what the user sees is what they would
pay. Remembering products yourself gets you none of that.

1. For Meta catalog products with `is_agentic_checkout_creation_enabled: true`, load `references/shopify-ucp.md` and follow its Cart section. Products without that capability have no cart, and neither does browser checkout; say so rather than improvising one.
2. Keep the `cart_id` for the rest of the conversation. It is internal state — never show it to the user.
3. Follow the Purchase workflow once the user is ready to check out their cart.

### Shopping Instagram links

1. Use `instagram-cli post` and `instagram-cli media-understanding` to fetch the shopping context for the provided Instagram link.
2. If the shopping context contains multiple products, ask the user which product they want to focus on.
3. If the shopping context contains product IDs, use `shopping product-details --product-id <product id>` to fetch the corresponding product details. Write a temporary `{"products": [...]}` JSON file whose entries copy `product.id`, `product.name`, `product.price`, `product.url`, and `product.images[0].url` verbatim from the product-details response into `product_id`, `price`, `name`, `url`, and `image_url`. Copy no field the response does not contain, and never take a name, price, or URL from the Instagram post. Pass that file and the copied product IDs to `shopping.resolve_results`. Do not execute a product search if you already have the relevant product ID, that wastes the user's time.
4. If the shopping context contains no product IDs, execute the product discovery workflow using the data provided in the shopping context.
5. Surface the found products in the shopping results widget and mention them via product markers in the text response.

