"""List changed issues. Use --record TITLE after public verification."""
import argparse,hashlib,json,re
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--record')
args=parser.parse_args()
ledger=Path(__file__).resolve().parents[1]/'reports/sun-sources.json'
state=json.loads(ledger.read_text()) if ledger.exists() else {}
def natural(p):
 return [int(x) if x.isdigit() else x.lower() for x in re.split('(\\d+)',p.name)]
for folder in sorted((Path.home()/'Documents/thesun').iterdir(),key=natural):
 if not folder.is_dir() or folder.name.startswith('.'):continue
 pages=[p for p in sorted(folder.iterdir(),key=natural) if p.is_file() and not p.name.startswith('.') and p.suffix.lower() in {'.jpg','.jpeg','.png','.heic','.tiff','.tif'}]
 if not pages:continue
 hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in pages]
 print(folder.name,len(pages),'unchanged' if hashes==state.get(folder.name) else 'pending')
 if args.record==folder.name:
  state[folder.name]=hashes
  ledger.write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n')
