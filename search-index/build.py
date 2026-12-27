"""Build search data from a live archive inventory tarball and its text files."""
import argparse
import json
import re
import tarfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote

from bs4 import BeautifulSoup

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('inventory', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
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
        if not kind or path.parts[0] == 'assets' or name == 'search.html':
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
        rows.append([quote(name), title[:240], kind, ' '.join(content.split())])
args.output.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
print(f'Indexed {len(rows):,} items')
