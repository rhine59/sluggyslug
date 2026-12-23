"""Install the shared loader on /new only. Preserve the original bytes in a private backup."""
import os,sys,re,stat,tempfile,shutil,hashlib
from pathlib import Path
root=Path('/volume1/web/slugs/new')
backup=Path('/volume1/docker/slugs-analytics/pages-before')
tag=b'<script defer src="/new/assets/slugs-traffic.js"></script>'
apply=sys.argv[1:]==['--apply']
assert root.resolve()==root and not backup.is_symlink()
files=[]
skips=[]
for base,dirs,names in os.walk(root):
 dirs[:]=[d for d in dirs if not d.startswith(('.','@','#'))]
 for n in names:
  p=Path(base)/n
  if p.suffix.lower() not in ('.htm','.html') or n.startswith('.') or p.is_symlink():continue
  b=p.read_bytes()
  if tag in b:continue
  m=re.search(br'</head\s*>',b,re.I) or re.search(br'</body\s*>',b,re.I)
  if not m and len(b)>1000 and 'Articles' in p.parts:
   m=re.search(br'(?<=</title>)',b,re.I)
  if not m or b'\0' in b[:10] or b'matomo.php' in b or p.stat().st_nlink!=1:
   skips.append(str(p.relative_to(root)));continue
  files.append((p,hashlib.sha256(b).digest(),m.start()))
print(len(files),'pending;',len(skips),'skipped',skips[:5],flush=True,file=sys.stderr)
if not apply:sys.exit()
import tarfile,io,shlex
def sha(b):return hashlib.sha256(b).digest()
backup.mkdir(mode=0o700,exist_ok=True)
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|') as tar:
 def add(name,b):
  info=tarfile.TarInfo(name)
  info.size=len(b)
  tar.addfile(info,io.BytesIO(b))
 cmds=['set -eu','cd /volume1/web/slugs/new','test "$(id -u)" = 1026']
 for j,(p,h,i) in enumerate(files):
  b=p.read_bytes()
  assert sha(b)==h and p.stat().st_uid==1026 and p.resolve()==p
  dest=backup/p.relative_to(root)
  dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():shutil.copy2(p,dest)
  assert dest.read_bytes()==b
  new=b[:i]+tag+b[i:]
  assert new.replace(tag,b'',1)==b
  add(str(j),new)
  q=shlex.quote(str(p))
  cmds.extend([f'p={q}', 'test "$(sha256sum < "$p" | cut -c1-64)" = '+h.hex(),
               't=$(mktemp "$p.XXXXXX")',f'cat "$1/{j}" > "$t"', 'chmod --reference="$p" "$t"',
               'test "$(sha256sum < "$t" | cut -c1-64)" = '+sha(new).hex(), 'mv "$t" "$p"'])
 add('apply.sh',('\n'.join(cmds)+'\n').encode())
