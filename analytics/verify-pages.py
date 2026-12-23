from pathlib import Path
base=Path('/volume1/docker/slugs-analytics/pages-before')
root=Path('/volume1/web/slugs/new')
tag=b'<script defer src="/new/assets/slugs-traffic.js"></script>'
n=0
for p in base.rglob('*'):
 if not p.is_file():continue
 target=root/p.relative_to(base)
 b=target.read_bytes()
 assert b.count(tag)==1 and b.replace(tag,b'')==p.read_bytes(),p
 assert target.stat().st_uid==1026,p
 n+=1
print(n,'backups matched')
assert n>0
