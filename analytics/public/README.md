# Public traffic summary

The Analytics menu opens the public 30-day report. The Synology container refreshes it daily at 02:00 Europe/London, covering completed local dates. All known countries and towns are included, even with one visit. Small traffic-source counts are grouped. The public JSON includes only dates, category labels and aggregate counts.

On the NAS, use docker compose --env-file ../.env -p slugs-public-analytics up -d from /volume1/docker/slugs-analytics/public. Check docker logs slugs-public-analytics and /new/analytics-data/traffic.json. The container uses the existing private Matomo Docker network and writes only the generated report. Keep .env and generated data out of Git.

Submitted archive searches and home search submissions are recorded through Matomo when tracking is enabled. The public summary includes counts and zero-result counts. It shows exact matches against the approved topic and year list in export.php only after at least three searches within the reporting window. Matomo's Site Search report holds full submitted terms.
