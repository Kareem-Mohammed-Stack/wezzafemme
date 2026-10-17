# Wezzafemme master theme

This theme is the master storefront. New stores keep this layout, header, cards, product page, cart drawer, and footer. They change the store name, logo, domain, primary color, and secondary color.

## Brand controls

Theme settings → **Brand** in `config/settings_schema.json`:

| Setting | What it changes |
| --- | --- |
| Primary | Buttons, header accents, collection cards, sale accents. `--color-primary` |
| Secondary | Main page background (`background-1`). `--color-secondary` |
| Accent | Highlight color. `--color-accent` |
| Contact email | FAQ, product tabs, and about copy that still contain the previous address |
| Shipping window | Default `3–5 days`. The only delivery timeframe |
| Return window | Default `14 days`. The only return window |

Those colors are printed in `layout/theme.liquid` and listed again in `assets/theme-tokens.css`.

The logo image setting is **Logo** (`settings.logo`). When it is empty, the header, footer, and favicon use `assets/brand-logo.png`. Replace that file for a new store, and keep the image’s own aspect ratio. The header wordmark uses the Shopify store name when the header **Text logo** setting is empty.

Checkout branding is set in Shopify Admin → Settings → Checkout. Use the same logo, centered, with the primary and secondary colors. The theme does not override checkout.

## Where to edit

| Piece | Files |
| --- | --- |
| Header and navigation | `sections/header.liquid`, `assets/orca-header.css`, `assets/orca-header.js` |
| Hero | `sections/slideshow.liquid` |
| Collections | `sections/collection-list.liquid`, `snippets/orca-collection-card.liquid`, `assets/orca-collections.css` |
| Product card | `snippets/card-product.liquid`, `assets/component-card.css` |
| Best sellers | `sections/featured-collection.liquid` |
| Main product | `sections/featured-product.liquid`, `sections/main-product.liquid`, `assets/section-main-product.css` |
| Product gallery | `assets/media-gallery.js` |
| Testimonials | `sections/orca-testimonials.liquid` |
| FAQ | `sections/orca-faq.liquid` |
| Cart drawer | `sections/cart-drawer.liquid`, `snippets/cart-drawer.liquid`, `assets/component-cart-drawer.css` |
| Footer | `sections/footer.liquid`, `assets/orca-footer.css` |
| Store name in titles | `snippets/orca-brand-text.liquid` |
| Shipping, returns, email, store name in copy | `snippets/store-copy.liquid` |
| Spacing, type, radius, shadows | `assets/theme-tokens.css` and the `{% style %}` block in `layout/theme.liquid` |

## Homepage

`templates/index.json`, in this order:

1. Slideshow (hero)
2. Collection list
3. Featured collection (Our Best Sellers)
4. Featured product
5. Testimonials
6. FAQ

The footer is `sections/footer-group.json`, not a block inside `index.json`. Extra sections currently sit after the FAQ. Leave them unless a store specifically asks to remove them.

## Shipping and returns

Customer-facing delivery copy is **3–5 days**. The return window is **14 days**. `snippets/store-copy.liquid` rewrites older shipping sentences, the 14-day return phrase, the previous email, and the previous store name when a section renders through it. Product accordions, the FAQ, the about page, and the best-sellers description already do.

## New store

1. Set the Shopify store name.
2. Set Brand → Primary and Secondary.
3. Add the logo in Theme settings → Logo, and replace `assets/brand-logo.png` if the logo setting is still empty.
4. Leave header Text logo empty so the store name is used.
5. Set Brand → Contact email, Shipping window, and Return window only when that store’s facts are different.
6. Replace products, collections, and images. Do not rebuild the header, cards, product page, cart drawer, or footer.

## Adding a section or component

Add a section under `sections/` and a JSON template entry when it belongs on a page. Put shared markup in `snippets/`. Put that component’s CSS in `assets/` with the same name. Add a JavaScript file only when the component needs behavior. Read colors from `--color-primary` and `--color-secondary` instead of a hex value.
