import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "site"
OUTPUT = ROOT / "dist"
DATA_FILE = SOURCE / "content.json"
ASSETS = ("style.css", "CV-Sylvie_Sidler.pdf", "animest2025.png", "script.js")
PAGES = {
    "home": ("index.html", "home.html"),
    "projects": ("projets.html", "projects.html"),
    "cv": ("cv.html", "cv.html"),
    "about": ("a-propos.html", "about.html"),
}
ALLOWED_CATEGORIES = {"stage", "event", "ecole"}


def require_https_url(value, label):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"{label} must be an absolute HTTPS URL")


def load_content():
    with DATA_FILE.open(encoding="utf-8") as content_file:
        data = json.load(content_file)

    required_pages = set(PAGES)
    if set(data.get("pages", {})) != required_pages:
        raise ValueError(f"content.json must define pages: {', '.join(sorted(required_pages))}")

    records = data.get("records")
    if not isinstance(records, list):
        raise ValueError("content.json must define records as a list")

    record_ids = set()
    for record in records:
        record_id = record.get("id", "")
        if not re.fullmatch(r"[a-z0-9-]+", record_id) or record_id in record_ids:
            raise ValueError(f"Invalid or duplicate record id: {record_id}")
        record_ids.add(record_id)
        if record.get("category") not in ALLOWED_CATEGORIES:
            raise ValueError(f"Invalid category for record {record_id}")
        if "github_url" in record:
            require_https_url(record["github_url"], f"github_url for {record_id}")

    featured_ids = data.get("home", {}).get("featured_projects", [])
    for record_id in featured_ids:
        if record_id not in record_ids:
            raise ValueError(f"Unknown featured project: {record_id}")
        record = next(item for item in records if item["id"] == record_id)
        if not record.get("featured_description"):
            raise ValueError(f"Featured project has no description: {record_id}")

    site = data.get("site", {})
    for key in ("linkedin", "github"):
        require_https_url(site.get(key, ""), f"site.{key}")
    require_https_url(data.get("animest", {}).get("website", ""), "animest.website")
    require_https_url(data.get("about", {}).get("telecom", {}).get("url", ""), "about.telecom.url")

    email = site.get("email", "")
    if not email or any(character in email for character in "\r\n<>\"'"):
        raise ValueError("site.email must be a plain email address")

    return data


def main():
    if OUTPUT.is_symlink():
        raise ValueError(f"Build output must not be a symlink: {OUTPUT}")

    data = load_content()
    templates = SOURCE / "templates"
    environment = Environment(
        loader=FileSystemLoader(templates),
        autoescape=select_autoescape(("html", "xml")),
        undefined=StrictUndefined,
    )
    records_by_id = {record["id"]: record for record in data["records"]}
    featured_records = [
        records_by_id[record_id]
        for record_id in data["home"]["featured_projects"]
    ]
    cv_records = [record for record in data["records"] if "cv" in record]

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for page_id, (filename, template_name) in PAGES.items():
        rendered = environment.get_template(template_name).render(
            data=data,
            site=data["site"],
            page=data["pages"][page_id],
            active_page=page_id,
            featured_records=featured_records,
            cv_records=cv_records,
        )
        (OUTPUT / filename).write_text(rendered, encoding="utf-8")

    for asset in ASSETS:
        source_asset = SOURCE / asset
        if not source_asset.is_file():
            raise FileNotFoundError(f"Required site asset not found: {source_asset}")
        shutil.copy2(source_asset, OUTPUT / asset)

    print(f"Built {len(PAGES)} pages in {OUTPUT}")


if __name__ == "__main__":
    main()
