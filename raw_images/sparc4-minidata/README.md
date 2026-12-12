# SPARC4 pipeline minidata

This is the full minidata set used by the
[SPARC4 pipeline](https://github.com/edermartioli/sparc4-pipeline). Its original
directory structure is preserved: observations are organized by channel and
date, with 99 FITS images for each of the four channels.

The [full image filelist](./filelist.sparc4-minidata.txt) links to all FITS files
in this set.

## Polarimetry subset

The `sparc4-minidata-polarimetry.zip` archive contains the Hilt 652
standard-polarization sequence from channel 1 on 2023-06-04, together with the
matching dome flats and zero frames. Its
[filelist](./filelist.sparc4-minidata-polarimetry.txt) references the images in
the full minidata set.

## Photometry subset

The `sparc4-minidata-photometry.zip` archive contains observations of CR3,
a field rich in stars, from channel 1 on 2023-06-05, together with the matching
dome flats and zero frames. Its
[filelist](./filelist.sparc4-minidata-photometry.txt) references the images in
the full minidata set.

## Downloading files with Astropy

Use `astropy.utils.data.download_file` to fetch either a prepared ZIP archive
or the files listed in a manifest. This example downloads the polarimetry
archive:

```python
from astropy.utils.data import download_file

archive_url = (
    "https://sparc4-dev.github.io/astropop-data/downloads/"
    "sparc4-minidata-polarimetry.zip"
)
archive_path = download_file(archive_url, cache=True)
```

To download individual images, choose one of the filelists above. The manifest
contains one image URL per line. Change the manifest filename below to
`filelist.sparc4-minidata.txt` for the full set or
`filelist.sparc4-minidata-photometry.txt` for photometry.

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
