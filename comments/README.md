# SLUGS photo comments

The /new pages load photo-comments.js independently of analytics preferences from the existing shared script tag. The interface becomes available after Web Station activates /new/photo-comments. The public site accepts plain text immediately. Each image path has its own thread. Links to full-size images use that image as the thread key. The Sun viewer uses the displayed full-size scan. The service accepts five posts per source address in ten minutes and holds rate records only in its private database.

On the NAS, run docker compose up -d --build from /volume1/docker/slugs-comments. Install the exact route once with sudo sh /volume1/docker/slugs-comments/install-route.sh. Verify GET and POST on the public endpoint and post a sample only to a designated test photo. The comments volume stores SQLite data. Preserve it on container recreation and use SQLite backup tools for consistent copies. The site mount is read-only.
