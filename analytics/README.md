# SLUGS analytics – private staging

The NAS currently denies SSH forwarding. The tunnel instructions apply only where the administrator permits forwarding. The installer is listening on NAS loopback only. Do not expose the installer publicly.

This stack starts Matomo and MariaDB only. It does not collect visits until a data source is configured. Keep the installer private. Do not forward 9089 on the router.

1. Run check.sh on the NAS with administrator privileges. Check the effective Web Station configuration for a dedicated SLUGS log or a hostname field. Never import a shared log unfiltered. Check rotation and earliest retained dates before promising historical reports.
2. Use a separate directory outside the website, e.g. /volume1/docker/slugs-analytics. Check port 9089 is available. Run ./setup.sh there. This creates a private .env on first use. Preserve it, both named volumes and the deployed image versions before upgrades. Never commit passwords, visitor data or database dumps.
3. Run ./test.sh after startup. From the Mac use
   `ssh -N -L 127.0.0.1:19089:127.0.0.1:9089 -p 2233 Goredale@granvillehouse.synology.me`
   and visit http://127.0.0.1:19089. Create a unique administrator login privately. Keep anonymous reports disabled.
4. Configure the site for https://slugs.org.uk/ and Europe/London. Separate /new and /new/ descendants from original pages. Check IP anonymisation, local geolocation and retention before import. Require a host filter and deduplication across rotated logs. Exclude automated traffic and count image requests separately from page views. Missing referrers are unknown, and location is approximate.
5. Verify one controlled request to each section appears once, check time, source and location reports and confirm anonymous visitors cannot see reports. No public endpoint is configured by these scripts.

Recreate containers with ./setup.sh. Stop with `docker compose -p slugs-analytics stop`. Keep the volumes. Recreating containers is not a database restore.

## Mac shortcut

Run ./connect.sh on the Mac to open or reuse the private connection through the chatgpt NAS account. Run ./connect.sh stop to close it. The tunnel does not survive a restart. The dashboard needs its own login. The NAS account is not a dashboard login.

## Web Station

The slugs.org.uk portal points to /volume1/web/slugs and currently inherits access_log off. The www portal has a separate root. No shared server logs should be imported. Site-specific logging requires a separate NAS administrative change. Docker access alone is sufficient for staging. The NAS shell may need /usr/local/bin added to PATH.
