import json
import re
import secrets
import smtplib
import sqlite3
import ssl
import threading
import time
from email.message import EmailMessage
from pathlib import Path

from flask import Flask, abort, request, render_template_string
from waitress import serve

ORIGIN = 'https://slugs.org.uk'
ENDPOINT = ORIGIN + '/new/changes-subscribe'
SENDER = 'rhine59@gmail.com'
SECRET = Path('/secret/gmail-app-password')
FEED = Path('/feed/changes.json')
DB = '/data/subscribers.sqlite3'
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4096

with sqlite3.connect(DB) as db:
    db.execute('''CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, token TEXT UNIQUE,
                active INTEGER, requested INTEGER, cursor TEXT)''')
    db.execute('CREATE TABLE IF NOT EXISTS requests (client TEXT, created INTEGER)')

def send(email, subject, text):
    message = EmailMessage()
    message['From'] = SENDER
    message['To'] = email
    message['Subject'] = subject
    message.set_content(text)
    with smtplib.SMTP_SSL('smtp.gmail.com',465,timeout=15,context=ssl.create_default_context()) as smtp:
        smtp.login(SENDER,SECRET.read_text().strip())
        smtp.send_message(message)

def updates():
    return json.loads(FEED.read_text())['updates']

def page(message, action=None, token=None):
    return render_template_string('''<!doctype html><html lang="en"><meta charset="utf-8">
<title>SLUGS changes digest</title><meta name="referrer" content="same-origin">
<main><h1>SLUGS changes digest</h1><p>{{ message }}</p>
{% if action %}<form method="post" action="/new/changes-subscribe">
<input type="hidden" name="action" value="{{ action }}"><input type="hidden" name="token" value="{{ token }}">
<button>{{ action|capitalize }}</button></form>{% endif %}
<p><a href="/new/changes.html">Back to Changes</a></p></main></html>''',message=message,action=action,token=token)

@app.after_request
def headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers['Content-Security-Policy'] = "default-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

@app.route('/changes-subscribe', methods=['GET','POST'])
def subscription():
    if request.method == 'GET' and not request.args:
        return {'ready':SECRET.is_file()}
    action = request.values.get('action','subscribe')
    token = request.values.get('token','')
    if action in ('confirm','unsubscribe'):
        with sqlite3.connect(DB) as db:
            row = db.execute('SELECT active,requested FROM subscribers WHERE token=?',(token,)).fetchone()
            if not row or (action=='confirm' and not row[0] and time.time()-row[1]>86400):
                return page('This subscription link has expired or is invalid.'),404
            if request.method == 'GET':
                return page('Confirm your email subscription.' if action=='confirm' else 'Stop receiving the archive digest.',action,token)
            # The one-time email token authorizes this action. Browsers may send
            # a null origin if a previously loaded form used no-referrer.
            if request.headers.get('Origin') not in (ORIGIN, 'null'):
                abort(403)
            if action=='confirm':
                if not row[0]:
                    cursor = next((x['time'] for x in updates()),'')
                    db.execute('UPDATE subscribers SET active=1,cursor=? WHERE token=?',(cursor,token))
                return page('You are subscribed.')
            db.execute('DELETE FROM subscribers WHERE token=?',(token,))
            return page('You are unsubscribed.')
    if request.method != 'POST' or request.headers.get('Origin') != ORIGIN:
        abort(403)
    if not SECRET.is_file():
        return page('Email subscriptions are temporarily unavailable. The RSS digest is available on the Changes page.'),503
    email = request.form.get('email','').strip().lower()
    if len(email)>254 or not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",email):
        return page('Enter a valid email address.'),400
    now=int(time.time())
    client=request.headers.get('X-Slugs-Client',request.remote_addr)
    with sqlite3.connect(DB) as db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('DELETE FROM requests WHERE created<?',(now-3600,))
        if db.execute('SELECT count(*) FROM requests WHERE client=?',(client,)).fetchone()[0]>=5:
            return page('Please try again in an hour.'),429
        existing=db.execute('SELECT active,requested FROM subscribers WHERE email=?',(email,)).fetchone()
        if existing and (existing[0] or now-existing[1]<3600):
            return page('If confirmation is needed, check your inbox.')
        token=secrets.token_urlsafe(32)
        db.execute('INSERT INTO requests VALUES (?,?)',(client,now))
        db.execute('INSERT OR REPLACE INTO subscribers VALUES (?,?,0,?,?)',(email,token,now,''))
    try:
        send(email,'Confirm your SLUGS archive digest',f'Confirm within 24 hours: {ENDPOINT}?action=confirm&token={token}')
    except (smtplib.SMTPException,OSError):
        with sqlite3.connect(DB) as db:
            db.execute('DELETE FROM subscribers WHERE email=? AND token=? AND active=0',(email,token))
        return page('Confirmation email could not be sent. Please try again later.'),503
    return page('Check your inbox to confirm your subscription.')

def digest_loop():
    while True:
        try:
            if SECRET.is_file() and FEED.is_file():
                recent=updates()
                with sqlite3.connect(DB) as db:
                    subscribers=db.execute('SELECT email,token,cursor FROM subscribers WHERE active=1').fetchall()
                    db.execute('DELETE FROM subscribers WHERE active=0 AND requested<?',(int(time.time())-86400,))
                for email,token,cursor in subscribers:
                    pending=[entry for entry in recent if entry['time']>cursor]
                    if not pending:
                        continue
                    summary='\n\n'.join(entry['date']+'\n'+'\n'.join(
                        f'{action}: {title}'+(f' — {ORIGIN}/new/{url}' if action!='Removed' else '')
                        for action,url,title in entry['items']) for entry in reversed(pending))
                    send(email,'SLUGS archive changes',summary+f'\n\nUnsubscribe: {ENDPOINT}?action=unsubscribe&token={token}')
                    with sqlite3.connect(DB) as db:
                        db.execute('UPDATE subscribers SET cursor=? WHERE token=?',(pending[0]['time'],token))
        except Exception as error:
            print('Digest delivery unavailable:',type(error).__name__,flush=True)
        time.sleep(300)

if __name__ == '__main__':
    threading.Thread(target=digest_loop,daemon=True).start()
    serve(app,host='0.0.0.0',port=8080,max_request_body_size=4096,threads=4)
