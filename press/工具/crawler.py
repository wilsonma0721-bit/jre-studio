#!/usr/bin/env python3
"""Hong Kong Government press releases to individual UTF-8 Markdown files. Python 3.9+."""
import argparse
import csv
import datetime as dt
import html
from html.parser import HTMLParser
import io
import os
from pathlib import Path
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlsplit, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import unicodedata

BASE = 'https://www.info.gov.hk/gia/general/'
HK = dt.timezone(dt.timedelta(hours=8))
ROOT = Path(__file__).resolve().parent
HIDDEN = dict.fromkeys(map(ord, '\u200b\u200c\u200d\u2060\ufeff\xad'), None)
def compact(s):
    return ' '.join(s.translate(HIDDEN).split())

def clean(s):
    return re.sub(r'[ \t\r\n\xa0]+',' ',s.translate(HIDDEN)).strip()

def address(url, href):
    if not href or href.startswith('#'):return ''
    target=urljoin(url,href.strip())
    if urlsplit(target).scheme.lower() not in ('http','https','mailto','tel'):return ''
    return quote(target,safe=':/?=#%&+@~;,$!*-_.')

def label(s):
    return s.replace('[','\\[').replace(']','\\]')

def plain(s):
    return clean(html.unescape(re.sub('<[^>]+>','',s)))

def index_entries(page, url):
    hits={}
    for m in re.finditer(r"""<a\b[^>]*?\bhref\s*=\s*["']([^"']+)["'][^>]*>(.*?)</a\s*>""",page,re.I|re.S):
        dest=urlsplit(urljoin(url,html.unescape(m[1])))
        if dest.hostname!='www.info.gov.hk':continue
        if not re.fullmatch(r'/gia/general/\d{6}/\d\d/P\d+[a-z]?\.htm',dest.path,re.I):continue
        title=plain(m[2])
        if title:hits['https://www.info.gov.hk'+dest.path]=title
    return hits

class Markdown(HTMLParser):
    """Convert only the article fragment, without evaluating scripts."""
    def __init__(self,url):
        super().__init__()
        self.url=url
        self.buf=[]
        self.lists=[]
        self.suppressed=0
        self.href=[]
        self.tables=[]

    def emit(self,s):
        self.buf.append(s)
    def handle_data(self,s):
        if not self.suppressed:
            self.emit(re.sub(r'[\s\xa0]+',' ',s.translate(HIDDEN)).replace('<','&lt;').replace('>','&gt;'))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ('script','style','noscript'):self.suppressed+=1
        if self.suppressed:return
        if tag=='br':self.emit('\n')
        elif tag in ('div','p','blockquote','section','h2','h3','h4'):self.emit('\n\n')
        elif tag=='a':
            dest=address(self.url,a.get('href',''))
            self.href.append(dest)
            if dest:self.emit('[')
        elif tag=='img':
            dest=address(self.url,a.get('src',''))
            if dest:self.emit('['+label(a.get('alt') or '圖片')+']('+dest+')')
        elif tag in ('b','strong'):self.emit('**')
        elif tag=='sup':self.emit('<sup>')
        elif tag=='sub':self.emit('<sub>')
        elif tag in ('ul','ol'):
            start=a.get('start','1') or '1'
            self.lists.append(int(start) if tag=='ol' and start.isdigit() else None)
            self.emit('\n\n')
        elif tag=='li':
            ordno=self.lists[-1] if self.lists else None
            self.emit('\n'+('- ' if ordno is None else f'{ordno}. '))
            if ordno is not None:self.lists[-1]+=1
        elif tag=='table':
            self.tables.append((self.buf,[]))
            self.buf=[]
        elif tag=='tr' and self.tables:
            self.tables[-1][1].append([])
        elif tag in ('td','th') and self.tables:
            self.buf=[]
            self.span=int(a['colspan']) if str(a.get('colspan')).isdigit() else 1
            self.span=min(100,max(1,self.span))
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'):self.suppressed=max(0,self.suppressed-1)
        if self.suppressed:return
        if tag in ('p','div','section','blockquote','h2','h3','h4'):self.emit('\n\n')
        elif tag in ('b','strong'):self.emit('**')
        elif tag in ('sup','sub'):self.emit('</'+tag+'>')
        elif tag=='a' and self.href:
            link=self.href.pop()
            if link:self.emit(']('+link+')')
        elif tag in ('ul','ol'):
            if self.lists:self.lists.pop()
            self.emit('\n\n')
        elif tag in ('th','td') and self.tables:
            rows=self.tables[-1][1]
            if not rows:rows.append([])
            cell='<br>'.join(clean(v) for v in ''.join(self.buf).splitlines() if clean(v))
            rows[-1].extend([cell.replace('|','\\|')]+['']*(getattr(self,'span',1)-1))
            self.buf=[]
        elif tag=='table' and self.tables:
            self.buf,rows=self.tables.pop()
            rows=[r for r in rows if any(r)]
            if not rows:return
            width=max(map(len,rows))
            rows.insert(1,['---']*width)
            self.emit('\n\n'+'\n'.join('| '+' | '.join(r+['']*(width-len(r)))+' |' for r in rows)+'\n\n')
    def render(self,fragment):
        self.feed(fragment)
        self.close()
        if self.tables:raise ValueError('表格未閉合')
        lines=[clean(v) for v in ''.join(self.buf).splitlines()]
        s='\n'.join(lines).strip()
        s=re.sub(r'\n{3,}','\n\n',s)
        s=re.sub(r'(?<![|\n])\n(?![\n|]|- |\d+\. )','  \n',s)
        return s

class TableHTML(HTMLParser):
    """Retain safe table structure for merged cells and multi-level tables."""
    def __init__(self, url):
        super().__init__()
        self.url=url
        self.content=[]
    def handle_starttag(self,tag,attrs):
        if tag not in ['table','thead','tbody','tfoot','tr','td','th','strong','b','em','br','a','sup','sub','ul','ol','li','p','caption']:return
        at=''
        for k,v in attrs:
            if k in ('colspan','rowspan') and v and v.isdigit():at+=' '+k+'="'+v+'"'
            if tag=='a' and k=='href' and address(self.url,v):at+=' href="'+html.escape(address(self.url,v))+'"'
        self.content.append('<'+tag+at+'>')
    def handle_endtag(self,tag):
        if tag in ['table','thead','tbody','tfoot','tr','td','th','strong','b','em','a','sup','sub','ul','ol','li','p','caption']:
            self.content.append('</'+tag+'>')
    def handle_data(self,s):
        self.content.append(html.escape(re.sub(r'[\r\n\t ]+',' ',s.translate(HIDDEN)),quote=False))
def convert(fragment,url):
    # Markdown cannot represent row/column spans. Preserve those tables as inline HTML.
    # Some old releases end the outside wrapper at </tbody>, e.g. P2026101400234.
    missing=len(re.findall(r'<table\b',fragment,re.I))-len(re.findall(r'</table\s*>',fragment,re.I))
    if missing>0 and re.search(r'</tbody>\s*(<br[^>]*>\s*)*(<div[^>]*>\s*(?:&nbsp;)?\s*</div>\s*)*$',fragment,re.I):
        fragment+='</table>'*missing
    protected=[]
    parts=[]
    offset=depth=0
    for tag in re.finditer(r'<(/?)table\b[^>]*>',fragment,re.I):
        if not tag[1]:
            if depth==0:begin=tag.start()
            depth+=1
        elif depth:
            depth-=1
            if depth==0:
                block=fragment[begin:tag.end()]
                if re.search(r'(?:rowspan|colspan)\s*=',block,re.I) or len(re.findall(r'<table\b',block,re.I))>1:
                    table=TableHTML(url);table.feed(block);table.close()
                    parts.extend([fragment[offset:begin],f'<br><br>ZZZ_ISD_TABLE_{len(protected)}_END<br><br>'])
                    protected.append(''.join(table.content))
                    offset=tag.end()
    parts.append(fragment[offset:])
    result=Markdown(url).render(''.join(parts))
    for i,table in enumerate(protected):result=result.replace(f'ZZZ_ISD_TABLE_{i}_END',table)
    return result

import json
import zipfile
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from collections import Counter
import tempfile

def counterpart(page,url,lang):
    tag='EN' if lang=='zh' else 'TC'
    link=re.search(r"""<a\b[^>]*?href=["']([^"']+)["'][^>]*>\s*<img\b[^>]*?id=["']hdr"""+tag+r"""Lnk["']""",page,re.I)
    if not link:return ''
    path=urlsplit(urljoin(url,link[1]))
    if path.hostname!='www.info.gov.hk' or not re.fullmatch(r'/gia/general/\d{6}/\d\d/P\d+\.htm',path.path):raise ValueError('無法辨識配對連結 '+url)
    return 'https://www.info.gov.hk'+path.path

def dateof(url):
    match=re.search('/general/(\\d{6})/(\\d\\d)/',url)
    return dt.datetime.strptime(''.join(match.groups()),'%Y%m%d').date()

def load_archive(folder):
    result={}
    if not folder:return result
    for archive in sorted(folder.glob('*.zip')):
        with zipfile.ZipFile(archive) as f:
            for n in sorted(f.namelist()):
                if not n.endswith('.xml'): continue
                for item in ET.fromstring(f.read(n)).findall('channel/item'):
                    u=item.findtext('link').replace('http://','https://')
                    result[u]=(item.findtext('pubDate'),item.findtext('title'),item.findtext('description'))
    return result

def article(url,title,lang,page,rss=None):
    day=dateof(url)
    paired=None
    extra={}
    if page is not None:
        paired=counterpart(page,url,lang)
        head=re.search(r"""<[^>]*\bid=["']PRHeadlineSpan["'][^>]*>(.*?)</span>""",page,re.S|re.I)
        title=(plain(head[1]) if head else '') or title
        start=re.search(r"""<(?:span|div)\b[^>]+\bid=["']pressrelease["'][^>]*>""",page,re.I)
        if not start:raise ValueError('找不到正文 '+url)
        rem=page[start.end():]
        cut=re.search(r"""<div\s+class=["'][^"']*\bmB15\b[^"']*["']""",rem,re.I)
        if not cut:raise ValueError('找不到公報末段 '+url)
        raw=rem[:cut.start()]
        stamp=plain(rem[cut.start():].split('btm_btn')[0])
        hm=re.search(r'(?:香港時間|HKT)\s*(\d{1,2})[時:](\d\d)',stamp)
        tm='%02d:%02d'%(int(hm[1]),int(hm[2])) if hm else ''
        dc=re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日',stamp)
        if dc and day!=dt.date(*map(int,dc.groups())):raise ValueError('日目錄與頁內日期不同 '+url)
        aside=page.split('id="rightContent"',1)[-1].split('id="footer"',1)[0] if 'id="rightContent"' in page else ''
        for att,text in re.findall(r'<a\b([^>]+)>(.*?)</a\s*>',aside,re.I|re.S):
            attrs={k.lower():html.unescape(v) for k,_,v in re.findall(r"""(\w+)\s*=\s*(["'])(.*?)\2""",att,re.S)}
            href=address(url,attrs.get('href',''))
            name=plain(text) or clean(attrs.get('title',''))
            if href and name:extra[href]=name
        source='web'
    else:
        t,rt,raw=rss[url]
        when=parsedate_to_datetime(t).astimezone(HK)
        if day!=when.date():raise ValueError('RSS 日期不符 '+url)
        tm=when.strftime('%H:%M')
        source='rss'
        raw,_,photos=raw.partition('<div id="photos">')
        for path in re.findall(r'<a[^>]*href="([^"]+)"',photos):
            href=address(url,path)
            if href:extra[href]='Photo '+str(len(extra)+1)
    if not title or not tm:raise ValueError('缺標題或時間 '+url)
    md=convert(raw,url)
    if not md:raise ValueError('空白正文 '+url)
    if extra:
        md+='\n\n### '+('附件及相關連結' if lang=='zh' else 'Attachments and related links')+'\n\n'
        md+='\n'.join('- ['+label(name)+']('+href+')' for href,name in extra.items())
    return dict(url=url,lang=lang,title=clean(title),time=tm,body=md,other=paired,source=source)

# Search aids based on explicit terms, never official labels.
SUBJECTS={
'區域發展與對外合作':r'大灣區|前海|河套|粵港|深港|區域合作|一帶一路|一國兩制|東盟|中東|跨境|國家發展|國家規劃|國家的發展規劃|五年規劃|通關|區域發展|國際合作|國際交流|境外辦事處|Greater Bay Area|Belt and Road|regional cooperation',
'消費與民生':r'食物安全|食品安全|食安|消費者|消委會|商品說明|網購|街市|小販|食肆|食品|餐飲|食物中毒|鮮活食品|日常用品|水費|物價|殯葬|骨灰龕|consumer|food safety',
'房屋與土地':r'房屋|房委會|公屋|居屋|租置|房協|劏房|簡樸房|住宅用地|賣地|土地供應|收地|土地共享|北部都會區|北都|危樓|強制驗樓|市區重建|樓宇維修|土地|樓宇|公營房屋|公共屋邨|屋邨|重建|安置|置業|租務|業主|分間單位|租戶|簡約公屋|樓價|樓市|樓花|物業管理|建造業|房地產|都市更新|housing|subdivided unit|Northern Metropolis|land supply',
'交通與基建':r'巴士|鐵路|地鐵|港鐵|的士|車費|渡輪|交通|機場|運輸|基建|行人天橋|泊車|隧道|智慧出行|道路工程|鐵道|車輛|車輛牌照|駕駛|電單車|貨車|電動可移動工具|共享單車|網約車|小巴|輕鐵|電車|飛行|鐵道|物流|行人路|違泊|貨運|船舶|航空|道路安全|車位|transport|railway|aviation|infrastructure|taxi',
'社福與人口':r'福利|長者|安老|殘疾|無障礙|護老|社福|照顧者|幼兒照顧|託兒|扶貧|社會保障|院舍|少數族裔|康復服務|人口政策|低收入|低薪|生育|綜援|露宿|弱勢|弱能|照護|照顧服務|無家者|無家可歸|家庭暴力|殘障|復康服務|智障|樂齡|長期照顧|獨居|高齡|銀髮|適老|扶助|慈善|social welfare|elderly|ageing|caregiver|carer|disabilit|poverty',
'醫療與衞生':r'醫療|醫院|醫管局|醫生|醫護|衞生|衛生|精神健康|基層醫療|傳染病|疫苗|藥物|流感|防疫|煙草|控煙|醫保|牙科|牙醫|牙齒|醫師|中醫|康健|病人|藥劑|疾病|癌症|醫藥|吸煙|長期病患|心理健康|防癌|精神科|護理|器官捐贈|診所|救護|急症|醫治|治療|門診|公共健康|診症|醫務|health|hospital|medical|vaccin',
'教育與青年':r'教育|青年|學生|院校|大學|幼稚園|幼兒園|幼教|中學|小學|教師|學校|師資|幼兒|青少年|兒童|學童|師生|教學|文憑試|專上|職專|書院|職教|學位|校園|學費|校舍|大專|院校|education|university|student|youth|school',
'勞工與人才':r'勞工|僱員|就業|失業|工資|職安|職業安全|人才|外勞|僱傭|強積金|再培訓|退休|僱主|勞動|勞資|僱用|人力資源|勞動力|職工|工時|工傷|薪酬|勞動人口|假期安排|職場|僱工|外傭|招聘|欠薪|labour|employment|talent|wages?|occupational safety',
'環境與能源':r'環境保護|環保|減廢|廢物|回收|再生能源|碳中和|碳排放|塑膠|生態|污染|能源|空氣質素|氣候|保育|可持續發展|低碳|電動車|綠色|生物多樣性|農業|漁農|水資源|食水|水務|污水|空氣質素|海洋公園|噪音|自然保育|防洪|防浸|河道|廚餘|減排|減塑|樹木|電力|電費|堆填區|垃圾|動物福利|environment|recycling|climate|sustainab|waste|renewable|carbon',
'經濟與財政':r'經濟|金融|財政|投資|利率|企業|貿易|稅務|稅收|稅率|關稅|財經|工商|商務|債券|資本市場|創業|產業|中小企|引資|發債|消費券|產值|通脹|零售|經營環境|債務|銀行|證券|財資|保險|融資|營商|出口貿易|econom|financ|investment|trade|budget|business|taxation',
'科技與數據':r'科技|創科|創新|人工智能|大數據|智慧城市|網絡安全|資訊安全|數字|數碼|私隱|數據中心|低空經濟|社交媒體|互聯網|智能|電子支付|數據|流動應用|電子政務|電訊|虛擬資產|電子商貿|數字化|網絡平台|technology|innovation|digital|cybersecurity|artificial intelligence|privacy',
'文化體育與旅遊':r'文化|藝術|體育|旅遊|運動員|體育館|非遺|博物館|圖書館|盛事|文物|演藝|電影|展覽|馬拉松|運動場|旅客|遊客|康樂|全運會|公共圖書|運動會|演出|音樂|表演|康體|culture|cultural|tourism|sports?|museum|heritage|arts\b',
'公共安全與法治':r'罪案|立法(?!會)|法案|法例|法治|司法|警務|消防|火警|詐騙|防騙|網騙|執法|工業意外|國家安全|安保|入境|海關|紀律部隊|火災|罪行|檢控|檢舉|打擊|禁毒|毒品|防火|棚網|棚架|走私|恐怖活動|虐待|欺凌|防災|非法|刑事|警察|反貪|貪污|救援|law enforcement|safety|legislation|crime|fraud|fire safety|justice',
'公共行政與地區':r'公共服務|公務員|地區治理|區議會|政府服務|政制|選舉|審計|申訴專員|施政報告|公營機構|政府採購|政府部門|地區工作|區域市政|社區會堂|投訴機制|地區服務|地區諮詢|規劃署|外判服務|公營服務|civil service|public service|public administration|election|policy address|district council',
}
REGEX=[(k,re.compile(v,re.I)) for k,v in SUBJECTS.items()]
def classify(title):
    tags=[k for k,r in REGEX if r.search(title)]
    for kind,pattern in [
      ('立法會答問',r'立法會[一二三四五六七八九十\d]+題|LCQ\d+'),
      ('諮詢與檢討',r'諮詢|檢討|諮議|consultation|review of'),
      ('政策與措施',r'方案|施政報告|財政預算案|試行|先導|支援措施|改善措施|資助計劃|藍圖|策略|修訂條例|建議|改革|新措施|試驗計劃|政策|推行|工作計劃|發展綱要|policy address|initiative|pilot scheme|strategy|blueprint|budget speech|reform'),
      ('數據與研究',r'數據|統計|數字|研究報告|調查結果|按揭|指數|人口普查|statistics|survey results'),
      ('演辭及回應',r'演辭|發言|談話|講話|致辭|致詞|回應|講辭|答問|speech by|remarks by|response to'),
      ('任命及人事',r'委任|任命|人事任免|任職|appointment'),
      ('日常通告',r'暫停|交通安排|特別通知|呼籲市民|泳灘|開放時間|紅旗|關閉|失蹤|被判|判囚|拘捕|檢獲|suspended|missing|special traffic|red flags')]:
        if re.search(pattern,title,re.I):return tags,kind
    return tags,'其他公報'

def stable(s):
    return unicodedata.normalize('NFC',s).casefold()
def fname(t,d,id_,used):
    s=clean(t).translate(str.maketrans('/\\:*?"<>|','／＼：＊？＂＜＞｜'))
    s=re.sub(r'[\x00-\x1f\x7f]','',s).strip(' .') or id_
    tail='_'+d.replace('-','')+'.md'
    if len((s+tail).encode())>248 or stable(s+tail) in used:
        tail='_'+id_+tail
        while len((s+tail).encode())>248:s=s[:-1]
    used.add(stable(s+tail))
    return s+tail

def format_pair(zh,en,used):
    obj=zh or en
    day=dateof(obj['url']).isoformat()
    urlid=obj['url'].rsplit('/',1)[1][:-4]
    name=fname(obj['title'],day,urlid,used)
    tags,kind=classify(obj['title'])
    if zh and kind=='立法會答問' and not tags:
        # Use the question when its short heading contains no matched keyword.
        probe=zh['body'][:750].split('答覆：')[0].split('答覆如下')[0]
        tags=[k for k,r in REGEX if r.search(probe)]
    path='公報/'+day[:4]+'/'+day[5:7]+'/'+name
    status='bilingual' if zh and en else ('zh_only' if zh else 'en_only')
    rec=dict(id=urlid,date=day,status=status,type=kind,topics=tags)
    for lang,item in [('zh',zh),('en',en)]:
        rec[lang+'_date']=dateof(item['url']).isoformat() if item else ''
        for key in ['title','url','time','source']:rec[lang+'_'+key]=item[key] if item else ''
    if zh and zh.get('pair_note'):
        rec['pair_note']=zh['pair_note']
        rec['related_en_url']=zh['other']
    rec['path']=path
    front='---\n'+''.join(k+': '+json.dumps(v,ensure_ascii=False)+'\n' for k,v in rec.items() if k!='path')+'---\n\n'
    def section(item,lang):
        if lang=='en' and rec.get('pair_note') and not item:
            return '## English\n\n> '+rec['pair_note']+' [Related English release]('+rec['related_en_url']+')'
        if not item:
            return ('## 繁體中文\n\n> 官方目錄未提供對應的中文稿。' if lang=='zh' else '## English\n\n> No corresponding English release is listed.')
        title=item['title']
        src='香港特別行政區政府新聞公報' if lang=='zh' else 'HKSAR Government Press Releases'
        published=dateof(item['url']).isoformat()
        return f"## {title}\n\n> {published} {item['time']} HKT · [{src}]({item['url']})\n\n"+item['body']
    doc=front+section(zh,'zh')+'\n\n---\n\n'+section(en,'en')+'\n'
    doc=doc.replace('---\n\n## ','---\n\n# ',1)
    if en and rec.get('pair_note'):
        doc=doc.replace('\n\n---\n\n## ', '\n\n> 配對說明　'+rec['pair_note']+'\n\n---\n\n## ',1)
    return rec,doc
import hashlib
import gzip, base64

def atomic(path,payload):
    if isinstance(payload,str):payload=payload.encode('utf-8')
    if path.is_file() and path.read_bytes()==payload:return
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(payload)
    os.replace(tmp.name,path)

def checksum(b):return hashlib.sha256(b).hexdigest()

class Downloader:
    def __init__(self,cache,delay,refresh=False):
        self.cache=cache
        self.delay=delay
        self.refresh=refresh
        self.lock=threading.Lock()
        self.next=0.0
    def hit(self,key):
        return not self.refresh and (self.cache/key).is_file()
    def get(self,url,key):
        p=self.cache/key
        if self.hit(key):return p.read_text(encoding='utf-8')
        if not url.startswith(BASE):raise ValueError('拒絕非公報網址')
        for trial in range(4):
            with self.lock:
                time.sleep(max(0,self.next-time.monotonic()))
                self.next=time.monotonic()+self.delay
            try:
                req=Request(url,headers={'User-Agent':'HKPressStudyArchive/1.0 (personal, incremental)'})
                with urlopen(req,timeout=24) as r:page=r.read().decode('utf-8-sig')
                if key.startswith('P'):
                    if 'id="pressrelease"' not in page:raise ValueError('回傳並非公報 '+url)
                elif not index_entries(page,url):raise ValueError('日目錄沒有公報 '+url)
                atomic(p,page)
                return page
            except Exception as exc:
                code=getattr(exc,'code',0)
                if trial==3 or code in (403,404):raise
                if code in (429,503):
                    h=exc.headers.get('Retry-After','')
                    with self.lock:
                        self.next=max(self.next,time.monotonic()+max(45*(trial+1),int(h) if h.isdigit() else 0))
                time.sleep(2**(trial+1))
    def get_index(self,day,lang):
        tail='c' if lang=='zh' else ''
        url=BASE+day.strftime('%Y%m/%d')+tail+'.htm'
        page=self.get(url,day.strftime('%Y%m%d')+tail+'.htm')
        result=index_entries(page,url)
        li=len(re.findall(r'<li>\s*<a\b',page,re.I))
        if not result or len(result)!=li:raise ValueError(f'目錄連結不完整 {url}, {len(result)}/{li}')
        if any(dateof(u)!=day for u in result):raise ValueError('目錄日期異常 '+url)
        return result

def read_day(day,dl,rss,pool):
    zh=dl.get_index(day,'zh')
    en=dl.get_index(day,'en')
    def get_article(entry):
        u,t,lang=entry
        key=u.rsplit('/',1)[1]
        if lang=='en' and u in rss and not dl.hit(key) and not dl.refresh:
            try:return article(u,t,lang,None,rss)
            except (KeyError,ValueError):pass
        return article(u,t,lang,dl.get(u,key))
    chinese=list(pool.map(get_article,[(u,t,'zh') for u,t in zh.items()]))
    extra={o['other'] for o in chinese if o['other']}-set(en)
    for u in sorted(extra):
        # Late-night translations can be listed under the next Hong Kong date.
        if dateof(u)==day:raise ValueError('中文稿指向同日目錄外的英文稿 '+u)
        outside=dl.get_index(dateof(u),'en')
        if u not in outside:raise ValueError('找不到跨日英文稿 '+u)
        en[u]=outside[u]
    english=list(pool.map(get_article,[(u,t,'en') for u,t in en.items()]))
    by_url={o['url']:o for o in english}
    # Sometimes one English press conference covers multiple Chinese releases.
    # Keep each original once, distinguishing a Chinese-only opening statement
    # from Q&A. Where there are several parts, follow the English backlink.
    groups={}
    for cn in chinese:
        if cn['other']:groups.setdefault(cn['other'],[]).append(cn)
    shared={}
    for u,candidates in groups.items():
        if len(candidates)<2:continue
        eng=by_url[u]
        if eng['source']!='web':
            eng=by_url[u]=article(u,en[u],'en',dl.get(u,u.rsplit('/',1)[1]))
        eligible=[c for c in candidates if '只有中文' not in c['title']]
        back=[c for c in candidates if c['url']==eng['other']]
        if not back:raise ValueError('多篇共用英文稿，無法確認對應關係 '+u)
        primary=eligible[0] if len(eligible)==1 else back[0]
        if primary not in eligible:raise ValueError('共用稿件標題與語言連結矛盾 '+u)
        shared[u]=primary
        for c in candidates:
            if c==primary:
                c['pair_note']='多份中文稿指向同一英文稿。'+('英文頁回連至標明「只有中文」的談話稿，英文答問與本篇中文答問合併。' if primary!=back[0] else '英文原文只收錄一次，按英文頁的中文連結歸入本篇。')+'兩種語言的內容並非逐句對譯。'
            else:
                c['pair_note']='本篇沒有獨立英文稿。官方英語連結與其他中文稿共用，英文正文已收錄於 '+primary['url'].split('/')[-1][:-4]+'。'
    pairs=[]
    for cn in chinese:
        enurl=cn['other']
        if enurl in shared and cn is not shared[enurl]:
            pairs.append([cn,None])
            continue
        eng=by_url.pop(enurl,None)
        if enurl and not eng:raise ValueError('重複使用英文公報 '+enurl)
        if eng and enurl not in shared and eng['other'] and eng['other']!=cn['url']:raise ValueError('雙向連結衝突 '+enurl)
        pairs.append([cn,eng])
    for eng in by_url.values():
        if eng['source']=='rss' and 'english only' not in eng['title'].lower():
            u=eng['url']
            eng=article(u,en[u],'en',dl.get(u,u.rsplit('/',1)[1]))
        if eng['other']:
            if dateof(eng['other'])!=day:
                # A cross-day item is always filed under its Chinese release date.
                # Verify the other end of the link before skipping this duplicate.
                u=eng['other']
                reverse=counterpart(dl.get(u,u.rsplit('/',1)[1]),u,'zh')
                if reverse!=eng['url']:raise ValueError('跨日語言連結異常 '+u)
                continue
            matching=[p for p in pairs if p[0]['url']==eng['other'] and p[1] is None]
            if len(matching)!=1:raise ValueError('英語版的中文連結未能核對 '+eng['url'])
            matching[0][1]=eng
        else:pairs.append([None,eng])
    used=set()
    return [format_pair(a,b,used) for a,b in sorted(pairs,key=lambda p:(p[0] or p[1])['url'])]

def index_sort(r):
    return r['date'],r['zh_time'] or r['en_time'],r['id']

def cache_reader(root,rows):
    # Text-only preview stored locally, split by month to avoid loading the full corpus.
    buckets={}
    for r in rows:buckets.setdefault(r['date'][:7],[]).append(r)
    for month,group in buckets.items():
        out=root/'工具'/'閱讀快取'/(month+'.js')
        sig=checksum(('view:2'+''.join(r['sha256'] for r in group)).encode())
        if out.exists():
            with out.open('rb') as f:
                if f.readline().strip()==('//'+sig).encode():continue
        text={}
        for r in group:
            src=(root/r['path']).read_text(encoding='utf-8')
            content=src.split('\n---\n\n',1)[-1]
            pair=content.rsplit('\n\n---\n\n## ',1)
            def readable(s):
                s=s.partition('\n\n')[2].partition('\n\n')[2].split('\n\n> 配對說明　')[0]
                s=re.split(r'\n### (附件及相關連結|Attachments and related links)',s)[0]
                s=re.sub(r'\[([^\n]+?)\]\(https?://[^)]+\)',r'\1',s)
                s=re.sub(r'</tr>',r'\n',s)
                s=re.sub(r'</t[dh]>',r'  |  ',s)
                s=re.sub(r'<br>',r' ',s)
                s=re.sub(r'<[^>]+>','',s)
                return re.sub(r'&(?:[A-Za-z0-9]+|#\d+|#x[0-9A-Fa-f]+);',lambda x:html.unescape(x[0]),s).strip()
            text[r['id']]=[readable(a) if r[lang+'_url'] else '' for lang,a in zip(('zh','en'),pair)]
        encoded=base64.b64encode(gzip.compress(json.dumps(text,ensure_ascii=False).encode('utf-8'),compresslevel=4,mtime=0)).decode()
        atomic(out,'//'+sig+'\nfeed("'+month+'","'+encoded+'")\n')

def write_index(root,records):
    rows=sorted(records.values(),key=index_sort,reverse=True)
    atomic(root/'公報索引.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    out=io.StringIO(newline='')
    keys='date status type topics zh_title en_title path zh_url en_url zh_date zh_time en_date en_time id zh_source en_source pair_note related_en_url'.split()
    w=csv.writer(out);w.writerow(keys)
    for r in rows:
        line=[]
        for k in keys:
            val='、'.join(r[k]) if k=='topics' else r.get(k,'')
            line.append("'"+val if val.startswith(('=','+','-','@')) else val)
        w.writerow(line)
    atomic(root/'公報索引.csv','\ufeff'+out.getvalue())
    template=Path(__file__).with_name('reader.tpl')
    if template.is_file():
        cache_reader(root,rows)
        data=[[r[k] for k in ('date','zh_title','en_title','status','topics','type','path','zh_url','en_url','id')]+[r.get('pair_note',''),r.get('related_en_url','')] for r in rows]
        code=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
        atomic(root/'公報檢索.html',template.read_text(encoding='utf-8').replace('/*SEED*/',code))
    return rows

def save_day(root,records,day,items):
    ds=day.isoformat()
    prev={r['path']:r for r in records.values() if r['date']==ds}
    new={r['path']:r for r,doc in items}
    if set(prev)-set(new):
        raise ValueError('原目錄已有改名或下架稿件，保留原檔。請另用 --output 指定新目錄比較 '+ds)
    for r,doc in items:
        r['sha256']=checksum(doc.encode('utf-8'))
        p=root/r['path']
        if p.is_file():
            saved=checksum(p.read_bytes())
            if saved not in (r['sha256'],prev.get(r['path'],{}).get('sha256')):
                raise ValueError('檔案曾被修改，已保留 '+str(p))
    for r,doc in items:
        atomic(root/r['path'],doc)
        records[r['id']]=r

def load_rows(root):
    fp=root/'公報索引.jsonl'
    if not fp.exists():return {}
    with fp.open(encoding='utf-8') as f:return {r['id']:r for r in map(json.loads,f) if r}

def main():
    p=argparse.ArgumentParser(description='下載香港特區政府新聞公報，中英合併。預設由最新已收錄日期前一天更新至香港今日。')
    p.add_argument('--start',type=dt.date.fromisoformat,help='首個歸檔日（以中文日期為準），YYYY-MM-DD')
    p.add_argument('--end',type=dt.date.fromisoformat,help='末日，含當天')
    p.add_argument('--output',type=Path,default=ROOT.parent)
    p.add_argument('--cache',type=Path,help='保留下載的原網頁，方便大批量斷點續傳')
    p.add_argument('--archives',type=Path,help='可選，DATA.GOV.HK 新聞公報 RSS 歷史 ZIP 資料夾，用於英文正文')
    p.add_argument('--refresh',action='store_true',help='即使有快取也重新下載')
    p.add_argument('--index-only',action='store_true',help='只從 JSONL 重建檢索頁與 CSV')
    p.add_argument('--delay',type=float,default=.42,help='每次網絡請求的最小間隔秒數')
    args=p.parse_args()
    root=args.output.resolve()
    records=load_rows(root)
    if args.index_only:
        if not records:p.error('找不到公報索引.jsonl')
        write_index(root,records);return 0
    today=dt.datetime.now(HK).date()
    end=args.end or today
    begin=args.start or (min(end,dt.date.fromisoformat(max(r['date'] for r in records.values()))-dt.timedelta(days=1)) if records else end)
    if not args.start and records:
        # A previous interrupted run can have complete days on both sides of a gap.
        stored={dt.date.fromisoformat(r['date']) for r in records.values()}
        low=min(stored)
        holes=[low+dt.timedelta(days=i) for i in range((end-low).days+1) if low+dt.timedelta(days=i) not in stored]
        if holes:begin=min(begin,min(holes))
    if not dt.date(2016,7,13)<=begin<=end<=today:p.error('日期應介乎 2016-07-13 與香港今日，開始日期不得晚於結束日期')
    if args.delay<.15:p.error('請求間隔太短')
    tmp=tempfile.TemporaryDirectory() if not args.cache else None
    try:
        dl=Downloader(args.cache or Path(tmp.name),args.delay,args.refresh)
        rss=load_archive(args.archives)
        errors=[];nchanged=0
        existing={dt.date.fromisoformat(r['date']) for r in records.values()}
        missing={dt.date.fromisoformat(r['date']) for r in records.values() if not (root/r['path']).exists()}
        auto=args.start is None
        if auto and missing and min(missing)<=end:begin=min(begin,min(missing))
        try:
            with ThreadPoolExecutor(4) as pool:
                for k in range((end-begin).days+1):
                    d=begin+dt.timedelta(days=k)
                    if not args.refresh and d in existing and d not in missing:
                        if not auto and d<today-dt.timedelta(days=1):continue
                        if auto and d<max(existing)-dt.timedelta(days=1):continue
                    try:
                        batch=read_day(d,dl,rss,pool)
                        save_day(root,records,d,batch)
                        nchanged+=1
                        counts=Counter(r['status'] for r,doc in batch)
                        print(d,len(batch),dict(counts),flush=True)
                        if nchanged%30==0:write_index(root,records)
                    except Exception as e:
                        errors.append((d,str(e)))
                        print('未完成',d,e,file=sys.stderr,flush=True)
                        if len(errors)>2 and errors[-3][0]==d-dt.timedelta(days=2):break
        finally:
            if records:write_index(root,records)
        print('已更新',nchanged,'日。庫內共',len(records),'篇，資料夾',root)
        if errors:
            print('請修正上述問題後按原範圍重跑，失敗日期的舊檔仍保留。',file=sys.stderr)
            return 1
        return 0
    finally:
        if tmp:tmp.cleanup()
if __name__=='__main__':sys.exit(main())
