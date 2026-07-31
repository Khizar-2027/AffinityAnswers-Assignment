# MDComputers Product Search Scraper

Scrapes product name, price, availability, and product URL from
[mdcomputers.in](https://mdcomputers.in) for a given search term, and saves
the results to a JSON file.

## Features

- Command-line search term via `argparse` — no hardcoded values
- Custom `requests` headers (User-Agent) so the request isn't rejected as a bot
- `response.raise_for_status()` + `try/except requests.RequestException` for
  network error handling
- 10-second request timeout
- Optional multi-page scraping (`--pages`) with a polite delay between requests
- Deduplicates products by link across pages
- Clean, formatted console output
- JSON export (`products.json` by default)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python scraper.py "external harddrive"
```

Scrape more result pages:

```bash
python scraper.py "external harddrive" --pages 3
```

Custom output file and request delay:

```bash
python scraper.py "external harddrive" -o results.json --delay 1.5
```

## Output

For each product, the script prints:

```
==================================================
Product Name : Western Digital Elements 1TB Portable External Hard Drive
Price        : ₹8,980
Old Price    : ₹14,000
Availability : N/A
Link         : https://mdcomputers.in/product/wd-elements-1tb-external-hard-drive-wdbhhg0010bbk-eesn
==================================================
```

and writes the full result set to JSON, e.g.:

```json
{
  "name": "Western Digital Elements 1TB Portable External Hard Drive",
  "price": "₹8,980",
  "old_price": "₹14,000",
  "availability": "N/A",
  "link": "https://mdcomputers.in/product/wd-elements-1tb-external-hard-drive-wdbhhg0010bbk-eesn"
}
```

See `sample_output.txt` and `sample_products.json` for a full real example
(search term: `external harddrive`, page 1).

## Design notes

- **MDComputers runs on OpenCart.** Product blocks are located using a short
  list of common OpenCart theme selectors (`.product-thumb`,
  `.product-layout`, `.product-block`). If none of those match — e.g. after
  a theme change — the scraper falls back to a heuristic: any anchor tag
  whose `href` matches `/product/<slug>`, walking up to its parent container.
  This makes the scraper more resilient to markup changes than a single
  hardcoded selector, at some cost of precision — worth calling out if asked
  about the trade-off in an interview.
- **Availability isn't always shown.** On MDComputers' search results pages,
  stock status generally isn't rendered as an explicit "In Stock / Out of
  Stock" label the way some other storefronts do it — it's really only
  implied by whether "Add to Cart" is active. Rather than guessing or
  fabricating a value, the scraper reports `"N/A"` when no stock text is
  found, and only reports `"In Stock"` / `"Out of Stock"` if that text is
  actually present in the markup.
- **Old price vs. current price:** many listings show a struck-through
  original price next to a discounted price. When two ₹ amounts are found in
  a product block, the first is treated as `old_price` and the second as the
  current `price`.

## Project structure

```
task1-mdcomputers-scraper/
├── scraper.py
├── requirements.txt
├── README.md
├── .gitignore
├── sample_output.txt
└── sample_products.json
```