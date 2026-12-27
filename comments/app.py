import sqlite3
import time
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from flask import Flask, abort, jsonify, request
from waitress import serve

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 8192
site = Path('/site')
origin = 'https://slugs.org.uk'
database = '/data/comments.sqlite3'

with sqlite3.connect(database) as db:
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY, photo TEXT, name TEXT, body TEXT, created INTEGER)')
    db.execute('CREATE INDEX IF NOT EXISTS photo_id ON comments(photo,id)')
    db.execute('CREATE TABLE IF NOT EXISTS rate (client TEXT, created INTEGER)')

def photo_key(value):
    if not isinstance(value, str) or len(value) > 2048:
        abort(400)
    path = unquote(urlsplit(value).path)
    if not path.startswith('/new/') or '\0' in path or '\\' in path:
        abort(400)
    relative = PurePosixPath(path[5:])
    if relative.is_absolute() or any(part.startswith('.') for part in relative.parts):
        abort(400)
    file = (site / relative).resolve()
    if not file.is_relative_to(site) or not file.is_file() or file.suffix.lower() not in {'.jpg','.jpeg','.png','.gif','.webp','.avif','.bmp','.svg','.tif','.tiff'}:
        abort(404)
    return file.relative_to(site).as_posix()

@app.after_request
def headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

@app.route('/photo-comments', methods=['GET','POST'])
def comments():
    with sqlite3.connect(database, timeout=5) as db:
        db.row_factory = sqlite3.Row
        if request.method == 'GET':
            key = photo_key(request.args.get('photo'))
            after = request.args.get('after', 0, type=int)
            rows = db.execute('SELECT id,name,body,created FROM comments WHERE photo=? AND id>? ORDER BY id LIMIT 50',(key,after))
            return jsonify([dict(row) for row in rows])
        if request.headers.get('Origin') != origin:
            abort(403)
        payload = request.get_json()
        if not isinstance(payload, dict):
            abort(400)
        key = photo_key(payload.get('photo'))
        name, body = payload.get('name'), payload.get('body')
        if not isinstance(name,str) or not isinstance(body,str):
            abort(400)
        name, body = name.strip(), body.strip()
        if not (1 <= len(name) <= 60 and 1 <= len(body) <= 1500):
            abort(400)
        now = int(time.time())
        client = request.headers.get('X-Slugs-Client', request.remote_addr)
        db.execute('BEGIN IMMEDIATE')
        db.execute('DELETE FROM rate WHERE created < ?', (now - 600,))
        if db.execute('SELECT count(*) FROM rate WHERE client=?',(client,)).fetchone()[0] >= 5:
            abort(429)
        db.execute('INSERT INTO rate VALUES (?,?)',(client,now))
        row = db.execute('INSERT INTO comments(photo,name,body,created) VALUES (?,?,?,?)',(key,name,body,now))
        return jsonify(id=row.lastrowid,name=name,body=body,created=now),201

if __name__ == '__main__':
    serve(app, host='0.0.0.0', port=8080, max_request_body_size=8192, threads=4)
