import html
import json
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "site"
OUTPUT = ROOT / "dist"
ASSETS = ("style.css", "CV-Sylvie_Sidler.pdf", "animest2025.png")
ACTIVE_LINKS = {"projects", "cv", "about"}


def main():
    template = (SOURCE / "templates" / "base.html").read_text(encoding="utf-8")
    pages = json.loads((SOURCE / "pages.json").read_text(encoding="utf-8"))
    OUTPUT.mkdir(exist_ok=True)

    for name, metadata in pages.items():
        if not re.fullmatch(r"[a-z0-9-]+", name):
            raise ValueError(f"Invalid page name: {name}")
        if metadata.get("active") not in ACTIVE_LINKS:
            raise ValueError(f"Invalid active navigation item for {name}")

        content = (SOURCE / "pages" / f"{name}.html").read_text(encoding="utf-8").strip()
        scripts = []
        for script in metadata.get("scripts", []):
            if Path(script).name != script:
                raise ValueError(f"Invalid script path for {name}: {script}")
            script_path = SOURCE / script
            if not script_path.is_file():
                raise FileNotFoundError(f"Script not found: {script_path}")
            scripts.append(f'<script src="{html.escape(script, quote=True)}" defer></script>')

        values = {
            "title": html.escape(metadata["title"], quote=True),
            "description": html.escape(metadata["description"], quote=True),
            "nav_projects": ' aria-current="page"' if metadata["active"] == "projects" else "",
            "nav_cv": ' aria-current="page"' if metadata["active"] == "cv" else "",
            "nav_about": ' aria-current="page"' if metadata["active"] == "about" else "",
            "content": content,
            "scripts": "\n".join(scripts),
        }
        rendered = template
        for key, value in values.items():
            rendered = rendered.replace("{{" + key + "}}", value)
        if re.search(r"\{\{[a-z_]+\}\}", rendered):
            raise ValueError(f"Unresolved template placeholder in {name}")
        (OUTPUT / f"{name}.html").write_text(rendered, encoding="utf-8")

    for asset in ASSETS:
        shutil.copy2(SOURCE / asset, OUTPUT / asset)

    for script in {script for page in pages.values() for script in page.get("scripts", [])}:
        shutil.copy2(SOURCE / script, OUTPUT / script)

    print(f"Built {len(pages)} pages in {OUTPUT}")


if __name__ == "__main__":
    main()
