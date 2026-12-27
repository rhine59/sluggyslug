"""Build search data from a live archive inventory tarball and its text files."""
import argparse
import json
import re
import sqlite3
import tarfile
from collections import defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import quote

from bs4 import BeautifulSoup

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('inventory', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--comments', type=Path)
args = parser.parse_args()
comments = defaultdict(list)
if args.comments:
    with sqlite3.connect(args.comments.as_uri() + '?mode=ro', uri=True) as db:
        db.execute('PRAGMA query_only=ON')
        for photo, name, body in db.execute('SELECT photo,name,body FROM comments ORDER BY id'):
            comments[photo].append(f'{name}: {body}')

types = {
    'Pages': '.htm .html', 'Photos': '.jpg .jpeg .png .webp .gif .avif .bmp .tif .tiff .svg',
    'Documents': '.pdf .txt .md .doc .docx .odt .xls .xlsx .csv .ppt .pptx .rtf',
    'Audio and video': '.mp3 .wav .ogg .mp4 .mov .webm .avi .m4a .mpeg .mpg',
    'Downloads': '.zip .gz .tgz .7z .rar .kmz .gpx .kml .swf',
}
extensions = {ext: kind for kind, values in types.items() for ext in values.split()}
with tarfile.open(args.inventory) as archive:
    names = json.load(archive.extractfile('.search-inventory'))
    members = {item.name: item for item in archive.getmembers() if item.isfile()}
    rows = []
    for name in sorted(set(names), key=str.casefold):
        path = PurePosixPath(name)
        kind = extensions.get(path.suffix.lower())
        support = path.parts[0] == 'assets' or any(part.lower() in ('thumbs', 'thumbnails', 'res') for part in path.parts[:-1])
        if not kind or (support and name not in comments) or name == 'search.html':
            continue
        title = re.sub(r'[_-]+', ' ', path.stem).strip()
        content = ''
        if kind == 'Pages' and name in members:
            soup = BeautifulSoup(archive.extractfile(members[name]).read(), 'html.parser')
            if soup.find('meta', attrs={'http-equiv': re.compile('^refresh$', re.I)}):
                continue
            heading = soup.find('h1') or soup.title
            if heading and heading.get_text(' ', strip=True):
                title = heading.get_text(' ', strip=True)
            for item in soup.select('script,style,template,nav,header,footer,noscript,[hidden]'):
                item.decompose()
            body = soup.find('main') or soup.body or soup
            content = ' '.join(body.stripped_strings)
        elif name in members:
            content = archive.extractfile(members[name]).read().decode('utf-8', 'replace')
        rows.append([quote(name), title[:240], kind, ' '.join(content.split()), comments.get(name, [])])
args.output.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
print(f'Indexed {len(rows):,} items and {sum(len(row[4]) for row in rows):,} public photo comments')
