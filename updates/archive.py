"""Non-commercial educational archive. Full text is extracted, never generated.
No remote script execution. Upstream removals do not erase the latest good copy."""
import os,json,re,time,hashlib,html,datetime as dt,sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request,urlopen
from html.parser import HTMLParser
import pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)
pymupdf.TOOLS.mupdf_display_warnings(False)
ROOT=Path(__file__).resolve().parents[1]
PRIVATE=(ROOT/'PRIVATE').exists()
DAY=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
SITE='https://raw.githubusercontent.com/wilsonma0721-bit/jre-studio/main/'
LOCAL=os.getenv('CACHE_DIR')
def rid(u):return hashlib.sha256(u.encode('utf8')).hexdigest()[:24]
def get(p,d):
 return json.loads(p.read_text('utf-8')) if p.is_file() else d
def save(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=s.encode() if isinstance(s,str) else s
 if p.exists() and p.read_bytes()==b:return
 tmp=p.with_suffix('.tmp')
 tmp.write_bytes(b);tmp.replace(p)
def jdump(p,d):
 save(p,json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
def allowed(u):
 x=urlsplit(u);host=x.hostname or ''
 return x.scheme=='https' and not x.username and (host.endswith('.gov.hk') or host=='www.legco.gov.hk' or host in {'www.mwc.org.hk','www.cmchk.org.hk','www.coms-auth.hk','www.eac.hk'} or u.startswith(SITE))
def fetch(u):
 if not allowed(u):raise ValueError('unsupported host')
 if LOCAL and not u.startswith(SITE):
  p=Path(LOCAL)/(rid(u)+'.raw')
  if p.is_file():return p.read_bytes()
  raise FileNotFoundError('pending')
 buf=bytearray();total=None
 # Request bounded ranges from the audit site, where large files can time out.
 ranged=urlsplit(u).hostname=='www.aud.gov.hk' and u.lower().endswith('.pdf')
 stop=time.monotonic()+130
 attempts=0
 while time.monotonic()<stop:
  headers={'User-Agent':'JREStudyRoom/2.0 (non-commercial study)'}
  start=max(0,len(buf)-256)
  if buf or ranged:headers['Range']='bytes='+str(start)+'-'+str(start+3_599_999)
  time.sleep(.28)
  try:
   with urlopen(Request(u,headers=headers),timeout=24) as f:
    if not allowed(f.url):raise ValueError('unexpected redirect')
    size=int(f.headers.get('Content-Length','0')) or None
    if f.status==206:
     match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',f.headers.get('Content-Range',''))
     if not match or int(match[1])!=start or total and total!=int(match[3]):raise ValueError('range mismatch')
     total=int(match[3]);size=int(match[2])-start+1
    else:
     start=0;total=size
    if total and total>200_000_000:raise ValueError('oversize')
    block=f.read((size or 200_000_000)+1)
    if not block or (size and len(block)!=size) or len(block)>200_000_000:raise ValueError('incomplete transfer')
    if f.status==206:
     if block[:len(buf)-start]!=buf[start:] or len(block)<=len(buf)-start:raise ValueError('overlap mismatch')
     buf[start:]=block
    else:buf=bytearray(block)
    if total and len(buf)<total:
     attempts=0;continue
    if bytes(buf[:4])==b'%PDF' and b'%%EOF' not in buf[-2048:]:
     buf.clear();total=None;raise ValueError('incomplete PDF')
    return bytes(buf)
  except Exception as err:
   attempts+=1
   if attempts>2 or getattr(err,'code',0) in (403,404):raise
   time.sleep(attempts)
 raise TimeoutError('time limit per item')
def kind(u):
 h=urlsplit(u).hostname
 if h=='www.aud.gov.hk':return 'audit'
 if h=='www.policyaddress.gov.hk':return 'policy'
 if h=='www.budget.gov.hk':return 'budget'
 if h=='www.legco.gov.hk':return 'legco'
 if h=='www.info.gov.hk':return 'press'
 if allowed(u):return 'official'
 return 'reading'
def manifest(root):
 docs={}
 def add(u,t):
  u=u.split('#')[0]
  if not u.startswith('https://') or kind(u)=='press':return
  docs.setdefault(u,{'t':t,'k':kind(u),'key':rid(u)})
 for i in [1,2,3,4]:
  for r in get(root/'current'/('source'+str(i)+'.json'),[]):
   t=r['t']
   if '/hansard/' in r['u']:t='會議過程正式紀錄 · '+r['u'].split('/')[-1].split('#')[0]
   add(r['u'],t)
   if r.get('summary'):add(r['summary'],t+' · 官方摘要')
 for k,t,scope,u,_ in get(root/'data/policy.json',[]):add(u,t)
 for title,summary,u in get(root/'updates/special.json',[]):
  add(u,title)
  if u.split('#')[0] in docs:docs[u.split('#')[0]]['summary']=summary
 for u,r in docs.items():
  if r['k']=='policy' and '/chapter' in u:r['t']=re.search(r'\d{4}',u)[0]+' 施政報告 · 第 '+re.search('chapter(\\d+)',u)[1]+' 章'
  if r['k']=='budget' and '/budget' in u and re.search(r'/budget\d+',u):r['t']=re.search(r'\d{4}',u)[0]+' 預算案 · '+r['t'].split(' · ')[-1]
 return docs

class Convert(HTMLParser):
 def __init__(self):
  super().__init__();self.a=[];self.avoid=0
 def handle_starttag(self,tag,attrs):
  if tag in ('style','script','noscript','footer','header','nav','svg'):self.avoid+=1
  if tag in ('p','br','h1','h2','h3','h4','h5','li','div','section','tr'):self.a.append('\n')
  if tag in ('td','th'):self.a.append(' | ')
 def handle_endtag(self,tag):
  if tag in ('style','script','noscript','footer','header','nav','svg'):self.avoid=max(0,self.avoid-1)
  if tag in ('p','li','td','th','div','h1','h2','h3','h4','h5','tr'):self.a.append('\n')
 def handle_data(self,v):
  if not self.avoid:self.a.append(v)
def convert(b,u,k):
 text='';pages=0;raw=False
 if b'%PDF-' in b[:256]:
  if b'%%EOF' not in b[-2048:]:raise ValueError('short PDF')
  with pymupdf.open(stream=b,filetype='pdf') as f:
   pages=len(f)
   if not pages:raise ValueError('empty PDF')
   pgs=[]
   for p in f:
    pgs.append(p.get_text('text').strip().replace('\0',''))
   total=sum(len(p) for p in pgs)
   raw=total<max(150,60*pages) or sum(len(x)<20 for x in pgs)>max(2,pages*.2) or sum(v.count('\ufffd') for v in pgs)>total*.02
   text='\n\n'.join('## PDF 第 '+str(i+1)+' 頁\n\n'+s for i,s in enumerate(pgs))
 else:
  if u.lower().endswith('.pdf'):raise ValueError('invalid PDF')
  try:s=b.decode('utf-8-sig')
  except UnicodeError:s=b.decode('big5hkscs','replace')
  if not re.search('<(?:html|body|p|table)\\b',s,re.I) or re.search(r'<title[^>]*>[^<]*(404|Not Found|Access Denied|找不到|不存在)',s,re.I):
   raise ValueError('invalid page')
  if k=='policy':s=re.split('(?i)<h2[^>]*class="h2"[^>]*>',s,1)[-1].split('<!-- Footer')[0]
  if k=='budget':s=re.split('(?i)<h1[^>]*>',s,1)[-1]
  c=Convert();c.feed(s)
  text='\n\n'.join(' '.join(v.split()) for v in ''.join(c.a).splitlines() if v.strip())
  if len(text)<80:raise ValueError('insufficient text')
 return text,pages,raw
def mirror(root=ROOT):
 target=root/'archive';ledger=target/'files.json'
 known=get(ledger,{})
 if PRIVATE:
  docs=get(Path(os.environ['MANIFEST']),{}) if os.getenv('MANIFEST') else json.loads(fetch(SITE+'current/manifest.json'))
 else:
  docs=manifest(root)
  jdump(root/'current/manifest.json',docs)
 if len(docs)<350:raise RuntimeError('incomplete source list')
 # Revisit mutable web pages every 14 days and PDFs every 120 days, staggered.
 pending=[];n=0;defer=0;deadline=time.monotonic()+600
 retries={x[0] for x in get(target/'retry.json',[])}
 checks=get(target/'last-check.json',{})
 def priority(pair):
  url=pair[0]
  return (url in known,url in retries,checks.get(url,''),url)
 for u,r in sorted(docs.items(),key=priority):
  k=kind(u);code=rid(u)
  if not PRIVATE and k not in ('policy','budget','audit'):continue
  if PRIVATE and k in ('policy','budget','audit'):continue
  if k in ('reading','press'):continue
  if k=='official' and not allowed(u):continue
  item=known.get(u,{})
  if item and (target/item['file']).is_file() and hashlib.sha256((target/item['file']).read_bytes()).hexdigest()==item['md']:
   if item['raw'] and not (target/(item['file'][:-3]+'.pdf')).is_file():item={}
   elif LOCAL:continue
   rate=1 if not item else (120 if item['pages'] else 14)
   if item and u not in retries and (checks.get(u)==str(DAY) or item.get('day')==str(DAY) or (DAY.toordinal()+int(code[:8],16))%rate):continue
  if not LOCAL and (n>=int(os.getenv('MAX_DOCS','60')) or time.monotonic()>deadline):
   defer+=1
   pending.append([u,'deferred'])
   continue
  try:
   if not LOCAL:n+=1;checks[u]=str(DAY)
   if not LOCAL:print("Checking",k,code,flush=True)
   b=fetch(u)
   if item.get('digest')==hashlib.sha256(b).hexdigest() and (target/item['file']).is_file() and hashlib.sha256((target/item['file']).read_bytes()).hexdigest()==item['md'] and (not item['raw'] or (target/(item['file'][:-3]+'.pdf')).is_file()):continue
   text,pages,raw=convert(b,u,k)
   if item and len(text)<item['length']*.48 and not raw:raise ValueError('unexpected loss of text')
   owner={'legco':'立法會（www.legco.gov.hk）','audit':'香港特別行政區政府審計署（www.aud.gov.hk）','budget':'香港特別行政區政府（www.budget.gov.hk）','policy':'香港特別行政區政府（www.policyaddress.gov.hk）'}.get(k,'香港特別行政區政府及原發布機構（'+urlsplit(u).hostname+'）')
   if urlsplit(u).hostname=='www.gov.hk':owner='香港特別行政區政府，來源為香港政府一站通（www.gov.hk）'
   header='# '+r['t']+'\n\n原文　<'+u+'>\n\n資料來源及版權　'+owner+'\n\n擷取於 '+str(DAY)+'，供個人研習。'+('PDF 依原始頁碼抽取文字，排版、圖表及註腳可能有缺漏。' if pages else '網頁轉為純文字，保留原文次序。')+'\n\n'
   dest=k+'/'+code+'.md'
   if raw:
    if len(b)>94_000_000:raise ValueError('large scanned PDF requires split')
    save(target/(k+'/'+code+'.pdf'),b)
    header+='[另存的原始 PDF]('+code+'.pdf)　文字層不足，請優先參看此檔。\n\n'
   body=header+'---\n\n'+text.replace('<','&lt;').replace('>','&gt;')+'\n'
   save(target/dest,body)
   known[u]=dict(file=dest,day=str(DAY),t=r['t'],length=len(text),pages=pages,raw=raw,digest=hashlib.sha256(b).hexdigest(),md=hashlib.sha256(body.encode()).hexdigest())
   n+=int(bool(LOCAL))
  except Exception as e:
   pending.append([u,str(e)[:100]])
   if not LOCAL:print('Retry or inspect',u,str(e)[:100],flush=True)
 labels={'audit':'審計署報告','policy':'施政報告','budget':'財政預算案','legco':'立法會文件','official':'政府諮詢及專題資料'}
 out=['# 政策文件備份','', '保存 '+str(len(known))+' 份不同的原始文件。同一文件的不同段落或 PDF 頁碼共用一份備份。更新會寫入 Git 版本記錄，原頁失效時保留舊檔。','']
 for k,label in labels.items():
  group=sorted([(u,v) for u,v in known.items() if kind(u)==k],key=lambda x:x[0],reverse=True)
  if not group:continue
  out+=['## '+label+'（'+str(len(group))+'）','']
  for u,v in group:
   if not (target/v['file']).is_file():raise RuntimeError('missing archived file')
   out+=['- ['+v['t'].replace('[','［').replace(']','］')+']('+v['file']+')　[來源]('+u+')'+('　[PDF]('+v['file'][:-3]+'.pdf)' if v['raw'] else '')]
  out.append('')
 if not LOCAL:jdump(target/'last-check.json',checks)
 jdump(ledger,known);jdump(target/'retry.json',pending)
 save(target/'README.md','\n'.join(out))
 print('Archive:',len(known),'processed:',n,'pending:',len(pending),'deferred:',defer,flush=True)
 return known,pending
if __name__=='__main__':mirror()

