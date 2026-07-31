#!/usr/bin/env python3
"""
scraper.py — MDComputers product search scraper

Scrapes product name, price, availability, and product URL for a given
search term from https://mdcomputers.in and saves the results as JSON.

Usage:
    python scraper.py "external harddrive"
    python scraper.py "external harddrive" --pages 3
    python scraper.py "external harddrive" -o results.json --delay 1.5

Notes on design:
    MDComputers runs on OpenCart. Listing pages there don't reliably expose
    an explicit "In Stock / Out of Stock" label the way some other stores
    do — it's mostly implied by whether "Add to Cart" is active. Rather than
    guessing, this scraper looks for stock text if present and otherwise
    reports "N/A" honestly instead of fabricating a value.

    Since theme markup (CSS class names) can change without notice, product
    containers are located using a short list of common OpenCart theme
    selectors first, then a link-pattern heuristic (any anchor pointing to
    "/product/...") as a fallback. If MDComputers changes its theme, update
    CONTAINER_SELECTORS below.
"""

import argparse
import json
import re
import sys
import time
from dataclasses import dataclass, asdict
from typing import List, Optional
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://mdcomputers.in/"
CONTAINER_SELECTORS = (".product-thumb", ".product-layout", ".product-block")
PRODUCT_LINK_RE = re.compile(r"/product/[a-z0-9\-]+/?$", re.IGNORECASE)
PRICE_RE = re.compile(r"₹\s?[\d,]+")
TOTAL_PAGES_RE = re.compile(r"\((\d+)\s+Pages?\)")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}
REQUEST_TIMEOUT = 10


@dataclass
class Product:
    name: str
    price: Optional[str]
    old_price: Optional[str]
    availability: str
    link: str

    def to_dict(self) -> dict:
        return asdict(self)


def build_search_url(term: str, page: int = 1) -> str:
    """Build a search results URL for the given term and page number."""
    params = {"route": "product/search", "search": term}
    if page > 1:
        params["page"] = page
    return f"{BASE_URL}?{urlencode(params)}"


def fetch_page(url: str) -> Optional[str]:
    """Fetch a page's HTML, returning None (and logging) on failure."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        print(f"[ERROR] Failed to fetch {url}: {exc}", file=sys.stderr)
        return None


def get_total_pages(soup: BeautifulSoup) -> int:
    """Parse the 'Showing X to Y of Z (N Pages)' footer text, if present."""
    text = soup.get_text(" ", strip=True)
    match = TOTAL_PAGES_RE.search(text)
    return int(match.group(1)) if match else 1


def find_product_containers(soup: BeautifulSoup):
    """Locate product blocks using known selectors, else a link heuristic."""
    for selector in CONTAINER_SELECTORS:
        containers = soup.select(selector)
        if containers:
            return containers

    containers = []
    seen_hrefs = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if PRODUCT_LINK_RE.search(href) and href not in seen_hrefs:
            seen_hrefs.add(href)
            containers.append(anchor.find_parent(["div", "li"]) or anchor)
    return containers


def parse_container(container) -> Optional[Product]:
    """Extract a Product from a single product container tag."""
    link_tag = next(
        (a for a in container.find_all("a", href=True) if PRODUCT_LINK_RE.search(a["href"])),
        None,
    )
    if link_tag is None:
        return None

    name = link_tag.get_text(strip=True) or link_tag.get("title", "").strip()
    if not name:
        return None

    link = link_tag["href"]
    if link.startswith("/"):
        link = BASE_URL.rstrip("/") + link

    text = container.get_text(" ", strip=True)
    prices = PRICE_RE.findall(text)
    old_price, price = (prices[0], prices[1]) if len(prices) >= 2 else (None, prices[0] if prices else None)

    if re.search(r"\bout of stock\b", text, re.IGNORECASE):
        availability = "Out of Stock"
    elif re.search(r"\bin stock\b", text, re.IGNORECASE):
        availability = "In Stock"
    else:
        availability = "N/A"

    return Product(name=name, price=price, old_price=old_price, availability=availability, link=link)


def scrape(term: str, max_pages: int = 1, delay: float = 1.0) -> List[Product]:
    """Scrape up to max_pages of search results for term, deduping by link."""
    products: List[Product] = []
    seen_links = set()
    page = 1
    total_pages = max_pages

    while page <= total_pages:
        url = build_search_url(term, page)
        print(f"[INFO] Fetching page {page}: {url}")
        html = fetch_page(url)
        if html is None:
            break

        soup = BeautifulSoup(html, "html.parser")

        if page == 1:
            discovered_pages = get_total_pages(soup)
            total_pages = min(discovered_pages, max_pages) if max_pages else discovered_pages

        containers = find_product_containers(soup)
        found_this_page = 0
        for container in containers:
            product = parse_container(container)
            if product and product.link not in seen_links:
                seen_links.add(product.link)
                products.append(product)
                found_this_page += 1

        print(f"[INFO] Found {found_this_page} products on page {page}")
        if found_this_page == 0:
            break

        page += 1
        if page <= total_pages:
            time.sleep(delay)  # be polite between requests

    return products


def print_products(products: List[Product]) -> None:
    if not products:
        print("No products found.")
        return
    for p in products:
        print("=" * 50)
        print(f"Product Name : {p.name}")
        print(f"Price        : {p.price or 'N/A'}")
        if p.old_price:
            print(f"Old Price    : {p.old_price}")
        print(f"Availability : {p.availability}")
        print(f"Link         : {p.link}")
    print("=" * 50)
    print(f"Total products: {len(products)}")


def save_json(products: List[Product], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([p.to_dict() for p in products], f, indent=2, ensure_ascii=False)
    print(f"[INFO] Saved {len(products)} products to {path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape product listings from MDComputers for a search term."
    )
    parser.add_argument("search_term", help='Search term, e.g. "external harddrive"')
    parser.add_argument("-o", "--output", default="products.json", help="Output JSON file path")
    parser.add_argument("-p", "--pages", type=int, default=1, help="Max result pages to scrape (default: 1)")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds to wait between page requests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    products = scrape(args.search_term, max_pages=args.pages, delay=args.delay)
    print_products(products)
    save_json(products, args.output)


if __name__ == "__main__":
    main()