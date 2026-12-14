#!/usr/bin/env python3
"""Scrape quotes.toscrape.com into CSV. Stdlib only.

The parser is separated from the network call so it can be tested with a
local HTML fixture. Run:
    python3 samples/scrape_quotes.py
"""

import csv
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

BASE_URL = "https://quotes.toscrape.com"


class QuoteParser(HTMLParser):
    """Extract quote text, author, and tags from quotes.toscrape.com markup."""

    def __init__(self):
        super().__init__()
        self.quotes = []
        self._in_quote_div = False
        self._in_text = False
        self._in_author = False
        self._in_tag = False
        self._text_parts = []
        self._author_parts = []
        self._tag_parts = []
        self._current = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "div" and "quote" in classes:
            self._current = {"quote": "", "author": "", "tags": []}
            self._in_quote_div = True
        elif self._in_quote_div and tag == "span" and "text" in classes:
            self._in_text = True
            self._text_parts = []
        elif self._in_quote_div and tag == "small" and "author" in classes:
            self._in_author = True
            self._author_parts = []
        elif self._in_quote_div and tag == "a" and "tag" in classes:
            self._in_tag = True
            self._tag_parts = []

    def handle_data(self, data):
        if self._in_text:
            self._text_parts.append(data)
        if self._in_author:
            self._author_parts.append(data)
        if self._in_tag:
            self._tag_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "span" and self._in_text:
            self._current["quote"] = "".join(self._text_parts).strip()
            self._in_text = False
        elif tag == "small" and self._in_author:
            self._current["author"] = "".join(self._author_parts).strip()
            self._in_author = False
        elif tag == "a" and self._in_tag:
            self._current["tags"].append("".join(self._tag_parts).strip())
            self._in_tag = False
        elif tag == "div" and self._in_quote_div:
            if self._current.get("quote"):
                self.quotes.append(self._current)
            self._current = {}
            self._in_quote_div = False


def fetch(url, timeout=20):
    request = Request(url, headers={"User-Agent": "python-automation-samples/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


def scrape(max_pages=3):
    quotes = []
    for page in range(1, max_pages + 1):
        url = f"{BASE_URL}/page/{page}/" if page > 1 else f"{BASE_URL}/"
        parser = QuoteParser()
        parser.feed(fetch(url))
        if not parser.quotes:
            break
        quotes.extend(parser.quotes)
    return quotes


def write_csv(quotes, path):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["quote", "author", "tags"])
        writer.writeheader()
        for item in quotes:
            writer.writerow(
                {
                    "quote": item["quote"],
                    "author": item["author"],
                    "tags": ";".join(item["tags"]),
                }
            )


def main():
    base = Path(__file__).resolve().parent
    quotes = scrape()
    output_path = base / "data" / "quotes.csv"
    write_csv(quotes, output_path)
    print(f"Scraped {len(quotes)} quotes")
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
