import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicate_ids = set()
        self.tags = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        attributes = dict(attrs)

        element_id = attributes.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)

        for attribute in ("href", "src"):
            value = attributes.get(attribute)
            if value:
                self.references.append(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def main():
    if len(sys.argv) != 2:
        print("Usage: validate_site.py <site-directory>", file=sys.stderr)
        return 2

    site_root = Path(sys.argv[1]).resolve()
    entrypoint = site_root / "index.html"
    if not site_root.is_dir() or not entrypoint.is_file():
        print(f"Site directory or entry point not found: {site_root}", file=sys.stderr)
        return 1

    errors = []
    pages = {}
    for page in sorted(site_root.rglob("*.html")):
        parser = PageParser()
        content = page.read_text(encoding="utf-8")
        parser.feed(content)
        parser.close()
        pages[page.resolve()] = parser

        relative_page = page.relative_to(site_root)
        if not content.lstrip().lower().startswith("<!doctype html>"):
            errors.append(f"{relative_page}: missing HTML5 doctype")
        for required_tag in ("html", "head", "body", "title"):
            if required_tag not in parser.tags:
                errors.append(f"{relative_page}: missing <{required_tag}> element")
        for element_id in sorted(parser.duplicate_ids):
            errors.append(f"{relative_page}: duplicate id '{element_id}'")

    for page, parser in pages.items():
        relative_page = page.relative_to(site_root)
        for reference in parser.references:
            url = urlsplit(reference.strip())
            if url.scheme or url.netloc:
                continue

            path = unquote(url.path)
            target = site_root / path.lstrip("/") if path.startswith("/") else page.parent / path
            target = target.resolve()
            if not target.is_relative_to(site_root):
                errors.append(f"{relative_page}: link escapes site directory: {reference}")
                continue

            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                errors.append(f"{relative_page}: missing local target: {reference}")
                continue

            fragment = unquote(url.fragment)
            target_parser = pages.get(target)
            if fragment and target_parser and fragment not in target_parser.ids:
                errors.append(f"{relative_page}: missing anchor in {reference}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    print(f"Validated {len(pages)} HTML pages and their local links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
