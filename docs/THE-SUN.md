# Adding issues of The Sun

Create one folder per issue in ~/Documents/thesun. Use the issue title as the folder name and number the photos in reading order. Say “go” in the project conversation.

## Publication checklist

1. Run `python3 scripts/sun-inventory.py` on the Mac. Skip unchanged folders. The ledger compares ordered file hashes. Removing a folder never deletes an issue.
2. Review upright previews in natural filename order. Record paper corners clockwise from top left in 250 × 334 coordinates. See reports/sun-1981-march-corners.json. Run `swift scripts/sun-crop.swift OUTPUT CORNERS.json FILES...` with the ordered original paths. Check margins, especially at the spine. Keep originals untouched.
3. Make proportional JPEG thumbnails within 640 × 840 pixels at quality 86. Use the live March 1981 gallery as the template, updating title, heading, links, figure count, alt text and thumbnail dimensions. Keep the back link. Add only the linked folder title, without year headers or extra labels, in date order in the live the-sun.html.
4. Upload media under /volume1/web/slugs/new/the-sun-media/ using a fresh directory for changed editions. Compare public HTTPS bytes before publishing the gallery and then index. Check live HTML hashes before replacing files. On interruption compare existing uploads and resume missing files only.
5. Verify both pages, update website/new HTML and both manifests, then run `python3 scripts/sun-inventory.py --record "March 1981"` with the actual folder title. Run `python3 scripts/check-site.py --links-only`. Commit only HTML, records, tools and documentation. Keep photos out of Git.

## Reading an issue

Select a scan and swipe left for the next page or right for the previous one. Navigation wraps within the issue. Arrow buttons and keyboard arrows also work. Close with × or Escape. Full size opens the original scan in another tab.

Retain assets/sun-viewer.css and the deferred assets/sun-viewer.js script in every new gallery. Keep each thumbnail inside the first link in its .sun-photo figure and link both it and the caption to the same full image.

Angus Wood is filed under People → Tributes & obituaries. Keep its existing gallery URL and media paths. Preserve this placement on future imports and never add it back to The Sun index during a refresh.

Songbook is a separate top-menu gallery. Its source folder is Songbook under Documents/thesun. The first import used IMG_6778.jpeg through IMG_6793.jpeg and excluded three unrelated screenshots. Keep it out of The Sun issue index.

The 1999, 2001 and 2002 scan galleries are listed under their years on Newsletters. Preserve their gallery URLs, media paths and placement when updating the Sun index.
