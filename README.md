# astropop-data
Sample data for ASTROPOP code and SPARC4 reduction.

## Downloading datasets

Each dataset is stored in its own directory under [`raw_images/`](./raw_images).
The GitHub Actions workflow creates one ZIP archive per dataset and publishes a
download page on GitHub Pages. Add a new dataset as another directory under
`raw_images/`; it will be included automatically the next time the workflow
runs.

The page is available at `https://<owner>.github.io/<repository>/` after GitHub
Pages has been configured to use GitHub Actions as its publishing source.
