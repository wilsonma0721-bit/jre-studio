/* Live source shelf. The existing lessons, saved answers and timer work independently. */
(()=>{
const names=['政府公報','施政報告','財政預算案','審計署','立法會']
const pub='https://github.com/wilsonma0721-bit/jre-studio/blob/main/archive/',priv='https://github.com/wilsonma0721-bit/jre-archive/blob/main/archive/'
const themes=T.map(t=>t.h[0]).concat(['醫療健康','教育家庭','公共財政','經濟發展','土地基建','治理及安全','其他'])
const focus=['如何同時縮短輪候時間及改善單位配對？','未能使用服務的人遇到哪些障礙？','如何判斷廢物是否真的減少？處理成本由誰承擔？','比較擴充設施與調整收費對不同使用者的影響。','服務對找到工作及留任分別有何影響？','受惠的是哪些地區和商戶？如何估計淨額外收益？','如何兼顧企業周轉與壞帳風險？','數碼渠道為誰節省時間？哪些人仍要依賴櫃位？','如何兼顧服務質素、可負擔性及病人安全？','受惠資格如何影響資源分配及家長選擇？','建議須承擔多少經常開支？若削減一成預算，保留哪部分？','如何衡量對本地就業及中小企的影響？','工期、成本和受影響居民的需要如何取捨？','哪項風險最急切？甚麼監察措施符合比例？','涉及哪兩方的利益？有甚麼可行的改進？']
const roles=['分辨已發生的事實、政府預期與未經證實的成效。','找出承諾、負責部門、時限與驗收標準。','找出金額和財政年度。分清撥款、預算與實際支出。','記下樣本和涉及年份。核對部門回應及其後的改善。','分開記錄質詢、建議和當局的回應，核實文件所處階段。']
let brief, paths, rows, pending={}, source='pick',tag='', term='',skip=0, active
const pathOK=x=>/^(policy|budget|audit|legco|official)\/[a-f0-9]{24}\.md$/.test(x)
const clean=r=>/^[A-Za-z0-9]+$/.test(r.id)&&/^https:\/\//.test(r.u)&&names[r.k]&&Array.isArray(r.tags)
function data(key){
 return pending[key]??=fetch('./current/'+key+'.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error();return r.json()}).catch(e=>{delete pending[key];throw e})
}
function links(r){
 return `<div class="flex sourceBtns">${r.k===0?link('./press/?id='+r.id,'公報庫中英對照'):''}${link(r.u,'官方原文')}${r.k===3&&r.summary?.startsWith('https://www.aud.gov.hk/pdf_ca/')?link(r.summary,'官方摘要'):''}${r.e&&r.e!==r.u?link(r.e,'English'):''}</div>`
}
function attach(){
 if(!paths)return
 for(const a of document.querySelectorAll('#main a[href^="https:"], #dbody a[href^="https:"]')){
  if(a.dataset.bound)continue
  a.dataset.bound=1
  const row=paths[a.href.split('#')[0]];if(!row)continue
  let el=document.createElement('button')
  if(row[0]==='private'&&pathOK(row[1])){
   el=document.createElement('a');el.href=priv+row[1];el.target='_blank';el.rel='noopener'
   el.textContent=row[2]?'私人備份 ↗':'查私人庫 ↗'
   el.title='須以獲授權的 GitHub 帳戶登入，新增文件可能仍在排程中。'
  }else if(row[0]==='note'){
   el.textContent='研習摘要';el.onclick=()=>pop('研習摘要',esc(row[1]))
  }else if(pathOK(row[0])){
   el.textContent='站內備份';el.onclick=()=>readCopy(row,a.hash)
  }else continue
  el.className='copyLink';a.after(el)
 }
}
async function readCopy([f,pages,raw],hash){
 const pageNr=Number(hash?.match(/page=(\d+)/)?.[1])||0
 const old=$('dbody').firstElementChild?.id==='practice'&&active
 const back=old?btn('← 返回練習',"newsTask('"+old.id+"')",'plain sm'):''
 pop('政府文件備份',back+'<p id="copyText">正在開啟保存的文件…</p>')
 const marker=$('copyText')
 try{
  let result=await fetch('./archive/'+f)
  if(!result.ok)throw Error()
  const txt=await result.text();if(!txt.startsWith('# '))throw Error()
  if(marker!==$('copyText'))return
  pop('政府文件備份',`<div class="flex">${back}${btn('下載 Markdown','saveArticle()','plain sm')}${link(pub+f,'GitHub 副本')}${raw?link(pub+f.replace('.md','.pdf'),'掃描 PDF'):''}${pages?'　共 '+pages+' 頁':''}</div><div class="gap"></div><div class="archived" id="copyText"></div>`)
  window.saveArticle=()=>download(txt.split('\n')[0].slice(2,88).replace(/[\\/:*?"<>|]/g,'_')+'.md',txt)
  const body=$('copyText')
  const v=txt.replaceAll('&lt;','<').replaceAll('&gt;','>').replace(/\n\n\n+/g,'\n\n')
  let pos=pageNr?v.indexOf('## PDF 第 '+pageNr+' 頁\n'):-1
  if(pos<0)body.textContent=v
  else{const point=document.createElement('b');point.textContent='第 '+pageNr+' 頁';body.append(v.slice(0,pos),point,v.slice(pos+v.slice(pos).indexOf('\n')));point.scrollIntoView({block:'center'})}
 }catch{if(marker===$('copyText'))marker.innerHTML='未能開啟站內副本。'+link(pub+f,'到 GitHub 閱讀')}
}
const watch=new MutationObserver(items=>{if(items.some(t=>Array.from(t.addedNodes).some(n=>n.nodeType===1&&(n.tagName==='A'||n.querySelector('a')))))attach()})
for(let id of ['main','dbody'])watch.observe($(id),{childList:true,subtree:true})
const sty=document.createElement('style')
sty.textContent=`.copyLink{color:var(--teal);background:var(--tint);padding:3px 9px;border-radius:7px;margin:3px 0 3px 6px;font-weight:600;line-height:1.75;font-size:13px;text-decoration:none;display:inline-block;vertical-align:middle}.archived{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.85}.freshbar{margin-top:16px;padding:18px 23px;border-left:4px solid #287872}.freshbar strong{display:block;font-size:18px}.sourceBtns{font-size:14px;margin-top:6px}.sourceBtns .copyLink{margin-left:0}.freshbar>div:first-child,.newsHit>div:first-child{flex:1 1 270px;min-width:0}.newsHit{border-bottom:1px solid var(--edge);padding:20px 0;overflow-wrap:anywhere}.newsHit h3{margin:5px 0;font-size:18px}.choice{padding:16px;border-radius:12px;background:var(--tint);margin:10px 0 17px}.newsGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:9px;margin:15px 0}.newsGrid button{border:1px solid var(--edge);padding:11px 15px;border-radius:12px;background:white}.newsGrid .chosen{background:var(--teal);color:white}.newsGrid .chosen small{color:#edf9f5}.newsGrid small{display:block;font-size:13px}#practice textarea{margin:5px 0 13px}#practice h3{margin-top:14px}#freshResults{scroll-margin-top:135px}@media(max-width:640px){.newsGrid{grid-template-columns:1fr 1fr}.newsGrid button{padding:9px 11px}.newsGrid button:last-child{grid-column:span 2}.freshbar{padding:14px}.newsHit{display:block}.newsHit>.btn,.newsHit>.plain{margin-top:10px}.newsHit h3{font-size:17px}}`
document.head.append(sty)
function headline(){
 if(!$('headline')||!brief)return
 let r=brief.chosen.find(x=>x.tags.includes(T[w].h[0]))||brief.chosen[0]
 if(!r)return
 $('headline').innerHTML=`<section class="panel freshbar"><div><div class="eyebrow">時事研習　／　${esc(r.tags[0])}　·　${esc(r.d)}</div><strong>${esc(r.t)}</strong><small>${esc(focus[themes.indexOf(r.tags[0])]||focus.at(-1))}</small></div><div class="flex">${btn('練習 15 分鐘 →',"newsTask('"+r.id+"')",'btn sm')}${btn('全部時事',"go('fresh')",'link sm')}</div></section>`
}
function status(){
 const day=brief.generated.slice(0,16).replace('T',' ')
 const late=Date.now()-Date.parse(brief.generated)>36*3600000
 return `<div class="row freshMeta"><div><small>香港時間 ${day} 更新</small> ${late?'<span class="pill">更新可能延誤</span>':''}</div><div class="flex">${link('./press/','全年公報庫')}${btn('查看更新與備份','sourceStatus()','link sm')}</div></div><div class="newsGrid">${join(names.map((n,i)=>{
  const v=brief.sources[n];return btn(''+n+'<small>'+v.count.toLocaleString()+(i?' 條索引':' 則近 94 天公報')+(v.errors.length?' · 待重試':'')+'</small>',"pickSource('"+i+"')",source==i?'chosen':'')
 }))}</div>`
}
window.sourceStatus=()=>{
 const st=brief.sources
 pop('資料更新與備份',`<p>香港時間每天約 06:17、18:17 開始抓取。排程可能延遲，遇到中斷會保留上次可用的檔案。主題按關鍵詞自動分類，研習題由本站編寫。</p>${join(names.map((n,i)=>`<div class="split"><b>${n}</b>　${esc(st[n].note)}<p class="sub">上次完整核對　${esc((st[n].success||'暫無').slice(0,16).replace('T',' '))}${st[n].errors.length?' · 部分資料待重試':''}</p></div>`))}<h3>已保存的政府文件</h3><p>施政報告 ${brief.backups.policy||0} 份、預算案 ${brief.backups.budget||0} 份、審計文件（含摘要） ${brief.backups.audit||0} 份。待重試的備份共 ${brief.retries||0} 份。同一份文件可能對應多個段落。公報另存中英合併 Markdown。</p><p>${link(pub+'README.md','公開備份目錄')}　${link(priv+'README.md','私人備份目錄')}　${link(pub+'retry.json','待重試清單')}</p><small>立法會、諮詢及部分部門文件另存於私人庫，約 07:21 和 19:21 核對。須以有權限的 GitHub 帳戶開啟。新文件可能尚未備份。表格、圖片及修訂請另核實原件。</small>`)
}

window.currentLessons=()=>head('時事研習','選一份材料，核對證據，再用中英文提出有條件的建議。',false)+'<div id="live">正在整理本期材料…</div>'
function board(){
 if(!$('live')||!brief)return
 $('live').innerHTML=status()+`<section class="panel newsList">
 <select id="feedSelect" aria-label="按資料來源篩選" onchange="pickSource(this.value)"><option value="all">篩選政府資料來源</option>${names.map((name,i)=>`<option value="${i}" ${source==i?'selected':''}>${name}　·　${brief.sources[name].count.toLocaleString()} 項</option>`).join('')}</select>
 <div class="row"><div class="flex">${[['pick','本期選讀'],['all','全部來源'],['saved','我的時事筆記']].map(([id,txt])=>btn(txt,"pickSource('"+id+"')",source===id?'btn sm':'plain sm')).join('')}</div><small>${names[source]?esc(names[source])+'　·　':''}依文件日期或上架日期排列</small></div><div class="gap"></div>
 <div class="tools"><input aria-label="搜尋時事" value="${esc(term)}" id="newsq" type="search" placeholder="搜尋標題，例如　公屋、AI、撥款" oncompositionend="newsFilter()" oninput="if(!event.isComposing)newsFilter()"><select id="newst" aria-label="時事議題" onchange="newsFilter()"><option value="">所有議題</option>${themes.map(t=>`<option ${t===tag?'selected':''}>${t}</option>`).join('')}</select>${btn('重設','pickSource("pick")','link sm')}</div>
 <div id="freshResults" aria-live="polite"></div></section>`
 draw()
}
window.searchNews=q=>{source='all';skip=0;term=q;tag='';go('fresh')}
window.pickSource=s=>{source=s;skip=0;term=tag='';board()}
window.newsFilter=()=>{
 tag=$('newst').value;term=$('newsq').value
 if(source==='pick'&&(tag||term)){source='all';const pos=$('newsq').selectionStart,isQ=document.activeElement===$('newsq');board();if(isQ){$('newsq').focus();$('newsq').setSelectionRange(pos,pos)}else $('newst').focus()}
 skip=0;draw()
}
window.moreNews=n=>{skip=n;draw();$('freshResults').scrollIntoView()}
const has=r=>['ev','cn','en'].some(x=>S.notes[x+r.id]?.trim())
function draw(){
 const box=$('freshResults');if(!box)return
 if(!rows&&!['pick','saved'].includes(source)){
  box.innerHTML='<p class="sub">正在讀取完整索引…</p>'
  openData().then(draw).catch(()=>{if(box===$('freshResults')&&!['pick','saved'].includes(source))box.innerHTML='索引未能載入。 '+btn('重試','retryNews()','link')})
  return
 }
 const parts=term.normalize('NFKC').trim().toLowerCase().split(/\s+/).filter(Boolean)
 const all=source==='pick'?brief.chosen:source==='saved'?Object.values(S.news||{}).filter(r=>clean(r)&&has(r)).reverse():rows
 const group=all.filter(r=>(!names[source]||r.k==source)&&(!tag||r.tags.includes(tag))&&parts.every(p=>[r.t,r.n,r.et,r.id,names[r.k],...r.tags].join(' ').normalize('NFKC').toLowerCase().includes(p)))
 const n=group.length
 if(skip>=n)skip=0
 const pager=`<div class="row split"><small>共 ${n.toLocaleString()} 項${n>12?'　·　第 '+(1+skip/12)+' / '+Math.ceil(n/12)+' 頁':''}</small><div class="flex">${skip?btn('上一頁','moreNews('+(skip-12)+')','plain sm'):''}${n>skip+12?btn('下一頁','moreNews('+(skip+12)+')','plain sm'):''}</div></div>`
 box.innerHTML=pager+(n?group.slice(skip,skip+12).map(r=>`<div class="row newsHit"><div><span class="num">${esc(r.tags.join(' · '))}</span>　<small>${esc(r.d)}　／　${names[r.k]} ${has(r)?'　·　已有筆記':''}</small><h3>${esc(r.t)}</h3><small>${esc(r.et||r.n)}</small>${links(r)}</div>${btn(has(r)?'繼續練習 →':'開始練習 →',"newsTask('"+r.id+"')",'plain sm')}</div>`).join(''):'<p>暫無符合條件的項目。選「全部來源」或換個關鍵詞再試。</p>')+(n>12?pager:'')
}
const openData=async()=>{if(!rows){let batch=await Promise.all(names.map((_,i)=>data('source'+i)));rows=batch.flat().filter(clean).sort((a,b)=>b.d.localeCompare(a.d))}}
window.retryNews=draw
window.studySources=()=>openData().then(()=>rows)
const findOther=r=>{
 const grams=t=>new Set((t.match(/[\u3400-\u9fff]+/g)||[]).flatMap(s=>Array.from(s.slice(1),(_,i)=>s.slice(i,i+2))))
 const g=grams(r.t)
 let best=null,score=0
 for(let b of rows||brief?.chosen||[]){
  if(b.k===r.k||r.u.split('#')[0]===b.u.split('#')[0])continue
  let match=[...grams(b.t)].filter(x=>g.has(x)).length
  let val=match+(b.tags.some(t=>t!=='其他'&&r.tags.includes(t))?1:0)
  if(match&&val>score&&val>=2){best=b;score=val}
 }
 return best
}
window.newsTask=async(id)=>{
 try{
  if(!rows){
   const before=$('main').firstElementChild
   await Promise.race([openData().catch(()=>{}),new Promise(resolve=>setTimeout(resolve,1200))])
   if(before!==$('main').firstElementChild||$('dialog').open&&$('practice')==null)return
  }
  const r=rows?.find(x=>x.id===id)||brief?.chosen.find(x=>x.id===id)||S.news?.[id]
  if(!r||!clean(r))throw Error()
  active=r;const topic=r.tags[0],wi=themes.indexOf(topic),other=findOther(r)
  const question=focus[wi]||focus.at(-1)
  pop('時事研習　／　15 分鐘',`<div id="practice"><span class="pill">${esc(topic)}</span>　<small>${esc(r.d)}　·　${names[r.k]}</small><h2>${esc(r.t)}</h2>${r.et?'<p>'+esc(r.et)+'</p>':''}${links(r)}
   <div class="choice"><b>研習問題</b><p>${esc(question)}</p>${other?`<small>按標題配對的另一份材料，先核實兩者範圍是否相同</small><p>${esc(other.d)}　·　${names[other.k]}<br>${esc(other.t)}</p>${links(other)}`:'<p>可到政策索引找另一年份或來源的材料，檢查同一指標有沒有變化。</p>'}</div>
   <h3>01　查證 · 5 分鐘</h3><p>${roles[r.k]} 抄下一個可核實的數字或條文，指出它不能證明甚麼。</p>${note('ev'+id,'原文位置、日期、單位及一項限制',3)}
   <h3>02　中文論證 · 5 分鐘</h3><p>回答上面的問題，解釋取捨，回應受影響人士最有力的反對理由。</p>${note('cn'+id,'我建議……，因為……。即使……，仍可透過……',4)}
   <h3>03　English briefing · 5 minutes</h3><p>Advise your director on the next step. Compare two options, identify a risk and state how you would measure results after six months.</p>${note('en'+id,'I recommend … The evidence suggests … One risk is … We should track …',4)}
   ${details('交卷前自查', '<ol><li>每個數字都有時點、分母和來源嗎？</li><li>兩個選項用同一準則比較了嗎？</li><li>指標能量度市民得到的結果嗎？例如以申請至獲服務的日數中位數衡量等候情況。</li></ol>')}
   <p class="sub">筆記會儲存在這個瀏覽器，可在「時事 → 我的時事筆記」重開。</p><div class="flex">${btn('匯出 Markdown','saveNews()')}${wi>=0&&wi<8?btn('回第 '+(wi+1)+' 週研習','go("topics",'+wi+')','plain'):''}${btn('看時事筆記',"go('fresh');pickSource('saved')",'plain')}</div></div>`)
  $('practice').addEventListener('input',()=>{
   S.news??={};S.news[id]=r;saved();if(page==='fresh')draw()
  })
  window.saveNews=()=>download('時事練習_'+r.d+'_'+id+'.md',['# '+r.t,r.d+' · '+names[r.k],r.u,other?'交叉核對　'+other.t+' '+other.u:'',question,...['ev','cn','en'].map((x,i)=>'## '+['查證','中文論證','English briefing'][i]+'\n\n'+(S.notes[x+id]||''))].join('\n\n'))
 }catch(e){console.error(e);tell('暫時無法開啟這份材料，請重試。')}
}
window.showUpdates=async()=>{
 if(['topics','fresh','library','home','cases'].includes(page)&&!paths)data('paths').then(x=>{paths=x;attach()}).catch(()=>{})
 if(page!=='home'&&page!=='fresh')return
 try{
  brief??=await data('brief')
  if(page==='home')headline()
  if(page==='fresh'){board();if(!rows)openData().catch(()=>{})}
 }catch{
  const el=$('live')||$('headline');if(el)el.innerHTML='暫時無法載入時事資料。 '+btn('重新載入','showUpdates()','link')+'　'+link('./press/','全年公報庫')
 }
}

})()

