import re,html,urllib.parse
EMAIL=re.compile(r'(?<![\w.+%-])[A-Z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Z0-9](?:[A-Z0-9.-]*[A-Z0-9])?\.[A-Z]{2,}(?![\w.-])',re.I)
PHONE=re.compile(r'(?<![\w])(?:\+\d(?:[\s().-]*\d){8,14}|\(?0[1-9](?:[\s().-]*\d){8,9})(?![\w]|[ \t.-]*\d)')
LOCAL=re.compile(r'\b(?:tel(?:ephone)?|phone|mobile|fax)\s*(?:number|no\.?|:)?\s*[:.]?\s*(\d(?:[ \t()-]*\d){4,10})(?!\w)',re.I)
def is_content_id(value):
 return 'cid_' in value.lower() and value.lower().endswith(('.jpg','.jpeg','.png','.gif','.html','.htm'))
def matches(s):
 found=[(m.start(),m.end(),'email') for m in EMAIL.finditer(s) if not is_content_id(m[0])]
 for m in PHONE.finditer(s):
  v=m[0];digits=re.sub(r'\D','',v)
  if v.startswith('+'):
   if not (10<=len(digits)<=15):continue
  elif len(digits) not in (10,11):continue
  # A decimal literal is not a telephone number.
  if re.match(r'^0\.[0-9]',v):continue
  found.append((m.start(),m.end(),'phone'))
 for m in LOCAL.finditer(s):found.append((m.start(1),m.end(1),'phone'))
 found.sort();out=[]
 for item in found:
  if out and item[0]<out[-1][1]:
   if item[1]>out[-1][1]:out[-1]=(out[-1][0],item[1],out[-1][2])
  else:out.append(item)
 return out
ENTITY=re.compile(r'&(?:#\d+|#x[0-9a-f]+|[a-z][a-z0-9]+);|%[0-9a-f]{2}',re.I)
def decoded(s):
 out=[];mapping=[];last=0
 for m in ENTITY.finditer(s):
  for i in range(last,m.start()):out.append(s[i]);mapping.append((i,i+1))
  v=urllib.parse.unquote(m[0]) if m[0].startswith('%') else html.unescape(m[0])
  for c in v:out.append(c);mapping.append((m.start(),m.end()))
  last=m.end()
 for i in range(last,len(s)):out.append(s[i]);mapping.append((i,i+1))
 return ''.join(out),mapping
def redact(s):
 view,mapping=decoded(s);found=matches(view)
 for a,b,kind in reversed(found):s=s[:mapping[a][0]]+'###'+s[mapping[b-1][1]:]
 return s,found
