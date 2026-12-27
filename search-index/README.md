# SLUGS archive search

The NAS rebuilds the public data in /volume1/web/slugs/new/search-data at 03:00 Europe/London. If it was offline, the container catches up on startup. The current index remains online until its replacement is complete. The container reads the website and writes only to search-data. It needs no network access at runtime.

On the NAS, run docker compose up -d --build in /volume1/docker/slugs-search-index. Check docker logs slugs-search-index and the public /new/search-data/archive-index.json. The output directory must be writable by UID 1026.

Search matches visible HTML and text file content, titles and paths. Binary files use filenames and paths. Hidden paths, generated thumbnails, empty files, redirects and site support assets are excluded. Generated JSON stays on the NAS.
