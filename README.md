# astropop-data
Sample data for ASTROPOP code and SPARC4 reduction.

## Downloading datasets

Datasets are stored under [`raw_images/`](./raw_images). The GitHub Actions
workflow creates one ZIP archive for each dataset filelist and publishes a
download page on GitHub Pages. Add a `filelist.txt` or
`filelist.<archive-name>.txt` to a dataset directory to publish an archive.

Archives use the files listed in `filelist.txt` or `filelist.<dataset>.txt`.
This lets smaller datasets reference images from a full dataset without
duplicating those images in the repository.

See the [SPARC4 minidata guide](./raw_images/sparc4-minidata/README.md) for
dataset selections and an Astropy example for downloading files from a
filelist. The [SPARC4 photometric time-series minidata guide](./raw_images/sparc4-minidata-lc/README.md)
describes the complete and channel 1 filelists.

The GitHub Pages download table shows each ZIP archive's size.

## Downloading with Astropy

Install Astropy, then download a prepared ZIP archive or read a filelist to
download individual FITS files. This example downloads the prepared
polarimetry archive:

```python
from astropy.utils.data import download_file

archive_url = (
    "https://sparc4-dev.github.io/astropop-data/downloads/"
    "sparc4-minidata-polarimetry.zip"
)
archive_path = download_file(archive_url, cache=True)
```

To download individual FITS files instead, read the selected manifest. Change
the manifest name to `filelist.sparc4-minidata.txt` for the full set or
`filelist.sparc4-minidata-photometry.txt` for photometry:

```python
from pathlib import Path
from astropy.utils.data import download_file

filelist_url = (
    "https://raw.githubusercontent.com/sparc4-dev/astropop-data/main/"
    "raw_images/sparc4-minidata/filelist.sparc4-minidata-polarimetry.txt"
)
filelist_path = download_file(filelist_url, cache=True)
image_urls = Path(filelist_path).read_text(encoding="utf-8").splitlines()
image_paths = [download_file(url, cache=True) for url in image_urls]
```

The page is available at `https://<owner>.github.io/<repository>/` after GitHub
Pages has been configured to use GitHub Actions as its publishing source.
