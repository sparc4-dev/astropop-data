from html import escape
from pathlib import Path
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = ROOT / "raw_images"
SITE_DIR = ROOT / "site"
DOWNLOADS_DIR = SITE_DIR / "downloads"


def build_page() -> None:
    datasets = sorted(
        (path for path in DATASETS_DIR.iterdir() if path.is_dir()),
        key=lambda path: path.name.casefold(),
    )
    if not datasets:
        raise RuntimeError(f"No dataset directories found in {DATASETS_DIR}")

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    for old_archive in DOWNLOADS_DIR.glob("*.zip"):
        old_archive.unlink()

    entries = []
    for dataset in datasets:
        archive_path = DOWNLOADS_DIR / f"{dataset.name}.zip"
        with ZipFile(archive_path, "w", compression=ZIP_DEFLATED) as archive:
            for path in sorted(dataset.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(DATASETS_DIR.parent))

        link = quote(f"downloads/{archive_path.name}")
        entries.append(
            f'<li><a href="{escape(link, quote=True)}">'
            f"{escape(dataset.name)}</a></li>"
        )

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "  <title>Astropop datasets</title>\n"
        "</head>\n"
        "<body>\n"
        "  <main>\n"
        "    <h1>Astropop datasets</h1>\n"
        "    <p>Download a dataset as a ZIP archive:</p>\n"
        f"    <ul>{''.join(entries)}</ul>\n"
        "  </main>\n"
        "</body>\n"
        "</html>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_page()
