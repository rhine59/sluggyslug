# SLUGS archive search

The NAS rebuilds the public data in /volume1/web/slugs/new/search-data at 03:00 Europe/London. If it was offline, the container catches up on startup. The current index remains online until its replacement is complete. The container reads the website and writes only to search-data. It needs no network access at runtime.

On the NAS, run docker compose up -d --build in /volume1/docker/slugs-search-index. Check docker logs slugs-search-index and the public /new/search-data/archive-index.json. The output directory must be writable by UID 1026.

Search matches visible HTML and text file content, titles and paths. Binary files use filenames and paths. Hidden paths, generated thumbnails, empty files, redirects and site support assets are excluded from ordinary results. Commented images in support folders are searchable. Generated JSON stays on the NAS.

The indexer reads public photo comment text and display names from the comments volume through a read-only SQLite connection. Each comment is attached to its photo's search record. Results can show matching comment text. The daily schedule includes new comments, and docker compose exec -T index python run.py --once --force refreshes on demand.

Each successful rebuild also compares indexed public URLs and their file metadata and searchable content against a baseline stored in the private change-state volume. The first rebuild establishes the baseline. Subsequent runs publish additions, updates and removals to the Changes page and RSS feed. Generated feeds, ignored thumbnails and hidden files stay outside the change list. Dates reflect when the NAS detected the changes. Keep the change-state volume when recreating the indexer.
