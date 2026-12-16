from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
DATASETS_DIR = ROOT / "raw_images"
SITE_DIR = ROOT / "site"
DOWNLOADS_DIR = SITE_DIR / "downloads"
RAW_GITHUB_ROOT = (
    "https://raw.githubusercontent.com/sparc4-dev/astropop-data/main"
)
DATASET_DESCRIPTIONS = {
    "opd_ixon_bc_hd5980": (
        "HD 5980 photometry tutorial observations from OPD, with bias and flat frames."
    ),
    "sparc4-minidata": (
        "Full SPARC4 pipeline minidata with observations from all four channels."
    ),
    "sparc4-minidata-polarimetry": (
        "Single-channel Hilt 652 polarization sequence with matching calibrations."
    ),
    "sparc4-minidata-photometry": (
        "Star-rich CR3 photometry field from single-channel SPARC4 observations, "
        "with matching calibrations."
    ),
    "sparc4-minidata-lc": (
        "SPARC4 photometric time-series observations of TOI 1853 from all four channels."
    ),
    "sparc4-minidata-lc-channel1": (
        "SPARC4 photometric time-series observations of TOI 1853 from channel 1."
    ),
}


def format_size(size: int) -> str:
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}" if unit != "B" else f"{size} B"
        value /= 1024
    raise RuntimeError(f"Unable to format file size: {size}")


def visible_files(directory: Path) -> list[Path]:
    return [
        path
        for path in directory.rglob("*")
        if path.is_file()
        and not any(
            part.startswith(".") for part in path.relative_to(directory).parts
        )
    ]


def files_from_filelist(filelist: Path) -> list[Path]:
    files = []
    for line_number, line in enumerate(
        filelist.read_text(encoding="utf-8").splitlines(), start=1
    ):
        url = line.strip()
        if not url:
            continue

        marker = "/blob/main/"
        url_path = urlsplit(url).path
        if marker not in url_path:
            raise RuntimeError(f"Unsupported URL in {filelist}:{line_number}")

        repo_path = unquote(url_path.split(marker, 1)[1])
        path = (ROOT / repo_path).resolve()
        if not path.is_relative_to(DATASETS_DIR.resolve()):
            raise RuntimeError(f"Filelist path is outside raw_images: {url}")
        if not path.is_file():
            raise FileNotFoundError(f"File listed in {filelist} does not exist: {url}")
        files.append(path)

    if not files:
        raise RuntimeError(f"No files listed in {filelist}")
    return files


def files_for_archive(dataset: Path, filelist: Path) -> list[Path]:
    files = [
        path
        for path in visible_files(dataset)
        if path.suffix.lower() != ".fits"
        and (not path.name.startswith("filelist.") or path == filelist)
    ]
    files.extend(files_from_filelist(filelist))
    return sorted(set(files))


def dataset_filelists(dataset: Path) -> list[tuple[str, Path]]:
    named_filelists = sorted(dataset.glob("filelist.*.txt"))
    if named_filelists:
        return [
            (filelist.name[len("filelist.") : -len(".txt")], filelist)
            for filelist in named_filelists
        ]

    filelist = dataset / "filelist.txt"
    if filelist.is_file():
        return [(dataset.name, filelist)]
    return []


def archive_member_path(dataset: Path, archive_name: str, source: Path) -> Path:
    if source.is_relative_to(dataset):
        relative = source.relative_to(dataset)
    else:
        source_dataset_name = source.relative_to(DATASETS_DIR).parts[0]
        source_dataset = DATASETS_DIR / source_dataset_name
        relative = source.relative_to(source_dataset)
    return Path("raw_images") / archive_name / relative


def dataset_description(archive_name: str, dataset: Path) -> str:
    if archive_name in DATASET_DESCRIPTIONS:
        return DATASET_DESCRIPTIONS[archive_name]

    readme = dataset / "README.md"
    if readme.is_file():
        for paragraph in readme.read_text(encoding="utf-8").split("\n\n"):
            text = " ".join(line.strip() for line in paragraph.splitlines()).strip()
            if text and not text.startswith("#"):
                return text.split(". ", 1)[0].rstrip(".") + "."

    return f"{archive_name} dataset assembled from its filelist."


def build_page() -> None:
    datasets = [
        (path, dataset_filelists(path))
        for path in DATASETS_DIR.iterdir()
        if path.is_dir()
    ]
    datasets = sorted(
        ((path, filelists) for path, filelists in datasets if filelists),
        key=lambda item: item[0].name.casefold(),
    )
    if not datasets:
        raise RuntimeError(f"No dataset filelists found in {DATASETS_DIR}")

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    for old_archive in DOWNLOADS_DIR.glob("*.zip"):
        old_archive.unlink()

    entries = []
    archive_names = set()
    for dataset, filelists in datasets:
        for archive_name, filelist in filelists:
            if not archive_name or archive_name in archive_names:
                raise RuntimeError(f"Duplicate or empty dataset name: {archive_name}")
            archive_names.add(archive_name)

            zip_path = DOWNLOADS_DIR / f"{archive_name}.zip"
            files = files_for_archive(dataset, filelist)

            with ZipFile(zip_path, "w", compression=ZIP_DEFLATED) as archive:
                for path in files:
                    archive.write(
                        path, archive_member_path(dataset, archive_name, path).as_posix()
                    )

            link = quote(f"downloads/{zip_path.name}")
            manifest_path = filelist.relative_to(ROOT).as_posix()
            manifest_url = (
                f"{RAW_GITHUB_ROOT}/{quote(manifest_path, safe='/')}"
            )
            description = dataset_description(archive_name, dataset)
            entries.append(
                f"<tr><th scope=\"row\">{escape(archive_name)}</th>"
                f"<td>{escape(description)}</td>"
                f'<td><a href="{escape(link, quote=True)}">ZIP</a></td>'
                f"<td>{format_size(zip_path.stat().st_size)}</td>"
                f'<td><a href="{escape(manifest_url, quote=True)}">filelist</a></td></tr>'
            )

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "  <title>Astropop datasets</title>\n"
        "  <style>\n"
        "    :root {\n"
        "      color-scheme: light;\n"
        "      font-family: system-ui, -apple-system, BlinkMacSystemFont, \"Segoe UI\", sans-serif;\n"
        "      color: #1f2937;\n"
        "      background: #f3f6fa;\n"
        "    }\n"
        "    * { box-sizing: border-box; }\n"
        "    body { margin: 0; line-height: 1.6; }\n"
        "    main {\n"
        "      width: min(100% - 2rem, 1200px);\n"
        "      margin: 3rem auto;\n"
        "      padding: clamp(1.25rem, 4vw, 2.5rem);\n"
        "      background: #fff;\n"
        "      border: 1px solid #e2e8f0;\n"
        "      border-radius: 16px;\n"
        "      box-shadow: 0 12px 32px rgb(15 23 42 / 7%);\n"
        "    }\n"
        "    h1, h2 { color: #102a43; line-height: 1.25; }\n"
        "    h1 { margin-top: 0; font-size: clamp(1.8rem, 4vw, 2.4rem); }\n"
        "    h2 { margin-top: 2.5rem; font-size: 1.35rem; }\n"
        "    p { color: #526579; }\n"
        "    .table-scroll { overflow-x: auto; border: 1px solid #dbe4ee; border-radius: 10px; }\n"
        "    table { width: 100%; min-width: 600px; border-collapse: collapse; text-align: left; }\n"
        "    th, td { padding: .85rem 1rem; border-bottom: 1px solid #e5ebf2; }\n"
        "    thead { background: #f0f5fa; color: #334e68; font-size: .82rem; letter-spacing: .04em; text-transform: uppercase; }\n"
        "    thead th { font-weight: 650; }\n"
        "    tbody th { color: #102a43; font-weight: 650; overflow-wrap: anywhere; }\n"
        "    tbody tr:last-child th, tbody tr:last-child td { border-bottom: 0; }\n"
        "    tbody tr:hover { background: #f8fbff; }\n"
        "    a { color: #1769aa; font-weight: 600; text-decoration: none; }\n"
        "    a:hover { color: #0b4f86; text-decoration: underline; }\n"
        "    a:focus-visible { outline: 3px solid #80c4f3; outline-offset: 3px; border-radius: 3px; }\n"
        "    pre { overflow-x: auto; padding: 1rem 1.2rem; border: 1px solid #dbe4ee; border-radius: 10px; background: #f6f8fb; color: #243b53; line-height: 1.5; }\n"
        "    @media (max-width: 600px) {\n"
        "      main { width: min(100% - 1rem, 1200px); margin: .5rem auto; padding: 1.25rem 1rem; border-radius: 12px; }\n"
        "    }\n"
        "  </style>\n"
        "</head>\n"
        "<body>\n"
        "  <main>\n"
        "    <h1>Astropop datasets</h1>\n"
        "    <p>Dataset descriptions, ZIP archives, and filelists:</p>\n"
        '    <div class="table-scroll">\n'
        "      <table>\n"
        "        <thead><tr><th>Dataset</th><th>Description</th><th>Download</th>"
        "<th>ZIP size</th><th>Filelist</th></tr></thead>\n"
        f"        <tbody>{''.join(entries)}</tbody>\n"
        "      </table>\n"
        "    </div>\n"
        "    <h2>Download a ZIP with Astropy</h2>\n"
        "    <p>This example downloads the polarimetry archive:</p>\n"
        "    <pre><code>from astropy.utils.data import download_file\n"
        "\n"
        'archive_url = "https://sparc4-dev.github.io/astropop-data/downloads/'
        'sparc4-minidata-polarimetry.zip"\n'
        "archive_path = download_file(archive_url, cache=True)\n"
        "</code></pre>\n"
        "    <h2>Download individual files with a filelist</h2>\n"
        "    <p>Choose a filelist above. This example downloads the polarimetry "
        "images; replace the manifest filename for the full or photometry set.</p>\n"
        "    <pre><code>from pathlib import Path\n"
        "from astropy.utils.data import download_file\n"
        "\n"
        'filelist_url = "https://raw.githubusercontent.com/sparc4-dev/astropop-data/main/'
        "raw_images/sparc4-minidata/filelist.sparc4-minidata-polarimetry.txt\"\n"
        "filelist_path = download_file(filelist_url, cache=True)\n"
        "image_urls = Path(filelist_path).read_text(encoding=\"utf-8\").splitlines()\n"
        "image_paths = [download_file(url, cache=True) for url in image_urls]\n"
        "</code></pre>\n"
        "  </main>\n"
        "</body>\n"
        "</html>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_page()
