import os
import fcntl
from changes import publish
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

zone = ZoneInfo('Europe/London')
lock = open('/state/rebuild.lock', 'a')
while True:
    target = Path('/output/archive-index.json')
    now = datetime.now(zone)
    today = now.replace(hour=3, minute=0, second=0, microsecond=0)
    if '--force' in sys.argv or not target.exists() or target.stat().st_mtime < (today if now >= today else today - timedelta(days=1)).timestamp():
        tmp = target.with_name(f'.archive-index.{os.getpid()}.tmp')
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with tempfile.TemporaryDirectory() as directory:
                inventory = str(Path(directory) / 'inventory.tar')
                subprocess.run([sys.executable, 'inventory.py', '/site', inventory], check=True)
                subprocess.run([sys.executable, 'build.py', inventory, str(tmp), '--comments', '/comments-db/comments.sqlite3'], check=True)
                tmp.chmod(0o644)
                publish(tmp, datetime.now(zone))
                os.replace(tmp, target)
            print(datetime.now(zone).isoformat(), 'index published', flush=True)
        except Exception as error:
            print('Index rebuild failed:', error, flush=True)
            tmp.unlink(missing_ok=True)
            if '--once' in sys.argv:
                raise
            time.sleep(300)
            continue
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    if '--once' in sys.argv:
        break
    now = datetime.now(zone)
    next_run = now.replace(hour=3, minute=0, second=0, microsecond=0)
    if next_run <= now:
        next_run += timedelta(days=1)
    time.sleep(min(300, max(1, next_run.timestamp()-now.timestamp())))
