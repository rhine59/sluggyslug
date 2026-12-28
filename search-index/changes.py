"""Record changes to indexed archive files and publish an RSS digest."""
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import unquote
from xml.etree.ElementTree import Element, SubElement, tostring
from email.utils import format_datetime

BASE = 'https://slugs.org.uk/new/'

def write_atomic(path, data):
    pending = path.with_name(f'.{path.name}.{os.getpid()}.tmp')
    pending.write_bytes(data)
    pending.chmod(0o644)
    os.replace(pending, path)

def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()

def publish(index, now):
    state = Path('/state/changes.json')
    previous = json.loads(state.read_text()) if state.exists() else None
    current = {}
    for url, title, kind, text, comments in json.loads(index.read_text()):
        path = Path('/site') / unquote(url)
        try:
            stat = path.stat()
        except FileNotFoundError:
            continue
        mark = [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns,
                hashlib.sha256(encode([title, text, comments])).hexdigest()]
        current[url] = [title, mark]
    history = previous['history'] if previous else []
    before = previous['files'] if previous else current
    events = []
    for url in sorted(before.keys() | current.keys()):
        if url not in before:
            events.append(['Added',url,current[url][0]])
        elif url not in current:
            events.append(['Removed',url,before[url][0]])
        elif current[url] != before[url]:
            events.append(['Updated',url,current[url][0]])
    if events:
        history.insert(0, {'time':now.isoformat(),'date':now.date().isoformat(),
                           'published':format_datetime(now),'items':events})
    baseline = previous['baseline'] if previous else now.date().isoformat()
    output = index.parent
    rss = Element('rss', version='2.0')
    channel = SubElement(rss, 'channel')
    SubElement(channel,'title').text = 'SLUGS archive changes'
    SubElement(channel,'link').text = BASE+'changes.html'
    SubElement(channel,'description').text = 'Updates from the daily SLUGS archive index.'
    for entry in history[:30]:
        item = SubElement(channel,'item')
        SubElement(item,'title').text = f"{entry['date']} · {len(entry['items'])} archive changes"
        SubElement(item,'link').text = BASE+'changes.html#'+entry['date']
        SubElement(item,'guid', isPermaLink='false').text = 'slugs-changes-'+entry['time']
        SubElement(item,'pubDate').text = entry['published']
        SubElement(item,'description').text = '\n'.join(f'{action}: {title}' for action, _, title in entry['items'])
    write_atomic(output/'changes.json', encode({'baseline':baseline,'updates':history}))
    write_atomic(output/'changes.xml', tostring(rss, encoding='utf-8', xml_declaration=True))
    write_atomic(state, encode({'baseline':baseline,'history':history,'files':current}))
    print(len(events),'archive changes',flush=True)
