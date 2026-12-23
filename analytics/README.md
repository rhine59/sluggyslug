# SLUGS analytics – live on /new

The active deployment uses the LAN dashboard and same-site tracking routes described below. SSH is only for administration. Use SLUGS Analytics.command on the Mac to open the dashboard. Choose site 1 and the required date range. Visitors reports cover visits, time and approximate location. Acquisition reports show sources when available. Behaviour reports show page views. Choose the vertical bar chart in reports offering that view. Page views and visits are different measures. Direct access can include missing referrer information.

The original site is excluded. The initial verification generated three page views, including one labelled SLUGS tracking verification. No historical visits were imported. The script tracks HTML page loads, not individual in-page image swipes. Blockers and privacy preferences can reduce recorded counts.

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

## LAN dashboard and /new tracking

Use SLUGS Analytics.command on the Mac on the local network. This starts a dedicated Chrome profile with granvillehouse.synology.me:9449 resolved to 192.168.1.99. DSM proxies HTTPS to 127.0.0.1:9089 with the SLUGS LAN only profile allowing 192.168.1.0/24 then denying all. No router forwarding. Matomo site ID 1.

Run bash stage.sh from the Mac for new HTML pages only. This requires both chatgpt and slugs-nas SSH access. The script writes private backups outside the site under pages-before and inserts one deferred script tag without re-encoding page text. The initial shared file is deliberately inert. Run verify-pages.py on the NAS immediately after first staging. Never restore the entire snapshot over later live edits.

The site-specific Web Station include is user.conf.slugs-analytics. Check the site UUID before using on another installation. install-route.sh needs NAS administrator privileges. It checks nginx configuration before and after, then reloads. Verify HTTPS GET /new/metrics/matomo.js returns JavaScript, GET /new/metrics/matomo.php is denied, and POST sends a test event to site 1. Verify dashboard access remains restricted and test the visitor location provider before relying on geographic reports. Only then deploy traffic.js as /new/assets/slugs-traffic.js. It disables tracker cookies, honours Do Not Track and GPC, strips page queries and uses the referrer origin. Pause collection by replacing the shared script with a comment. For rollback remove only the dedicated user.conf.slugs-analytics include and test nginx configuration before reloading. No log imports.

## SLUGS Traffic dashboard

The launcher opens dashboard 2 for site 1. Dashboard → SLUGS Traffic is separate from the original Dashboard. Its widget always covers 30 calendar days ending today, Europe/London, all visits. Global date and segment controls do not change this widget. Daily visits count sessions rather than page views. Countries, cities, acquisition channels and referring websites use Matomo reporting APIs. A referring website may be absent for direct, search or privacy-restricted visits. Reload the dashboard for updated Matomo reports.

The SlugsTraffic plugin lives in the persistent Matomo app volume. To reinstall after restoring a fresh app, copy the SlugsTraffic folder into /var/www/html/plugins/ in slugs-analytics, then run docker exec -u www-data slugs-analytics php console plugin:activate SlugsTraffic. In Manage Dashboard create a new empty single-column dashboard named SLUGS Traffic and add the SLUGS traffic · last 30 days widget from Visitors. Update the launcher's subcategory if the new dashboard ID differs. Verify as a signed-in viewer with access to site 1. To remove, remove just that widget and deactivate SlugsTraffic. The plugin requires Matomo 6.x.
