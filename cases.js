/* The additional mock sets share the study room's timer, local progress and exports. */
(()=>{
'use strict'
const css=document.createElement('style')
css.textContent=`
.c-hero{position:relative;overflow:hidden;padding:30px 34px;background:#e3eee6;border:1px solid #d0e2d6;border-radius:19px;isolation:isolate}
.c-hero p{max-width:670px;margin:4px 0 18px}.c-hero h1{margin:0 0 9px}.c-hero svg{position:absolute;right:0;bottom:-5px;height:100%;max-width:38%;z-index:-1}
.c-hero article{max-width:66%}.c-shelf{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.c-set{position:relative;padding:22px 26px;background:white;border:1px solid var(--edge);border-radius:15px;min-width:0}
.c-set h2{margin:0;font-size:23px}.c-set .sub{margin:7px 0 16px}.c-set .row{gap:8px}.c-slot{padding:14px 0 0;margin-top:13px;border-top:1px solid var(--edge)}
.c-slot strong{display:block;font-size:17px;margin-top:3px}.c-slot .flex{gap:14px}.c-slot>div:first-child{flex:1 1 230px;min-width:0}
.c-slot .link{font-size:14px}.c-slot small{font-size:13px}.c-id{display:inline-block;margin-right:10px;color:var(--rust);font:italic 23px Georgia,serif}
.c-top h1{font-size:clamp(25px,2.7vw,33px);margin:10px 0 0}.c-top .tabs{margin:0}.c-top{margin-bottom:20px}
.c-content .sheet p,.c-prose{line-height:1.94;font-size:17px}.c-content [lang=en] p,.c-content [lang=en] .c-prose{line-height:1.74;font-size:17px;font-family:Georgia,serif}
.c-content th,.c-content td{padding:9px 6px;font-size:14px}.c-content h3{margin-top:18px}
.c-content .sheet>h3,.c-question{color:var(--teal)}.c-label{color:var(--teal);font-size:14px;font-weight:bold;margin-bottom:4px}
.c-nav{display:flex;border-bottom:1px solid #c8d6cf;gap:26px;margin:12px 0 21px}
.c-nav button{padding:11px 0 9px;font-weight:600;color:var(--muted);border-bottom:3px solid transparent}
.c-nav .current{color:var(--teal);border-color:#df6235}
.c-option{display:flex;align-items:start;gap:12px;border:1px solid var(--edge);border-radius:10px;padding:10px 13px;margin-bottom:9px;width:100%}
.c-option b{color:var(--teal)}.c-option:hover,.c-option.sel{background:#edf5f0;border-color:#287872}
.c-option.sel{box-shadow:inset 3px 0 var(--teal)}.c-evidence{padding:19px 0 0;border-top:1px solid var(--edge);margin-top:19px}
.c-prose{margin:0}.c-read{padding:30px 38px}.c-para{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,29%);gap:30px;align-items:start;margin-top:22px}
.c-para aside{padding:6px 0 6px 17px;border-left:3px solid #e09665;font-size:15px;color:#4f6763}.c-para aside b{display:block;color:var(--rust);margin-bottom:3px}
.c-para h3{margin:0 0 4px;font:600 18px Georgia,serif}.c-read.clean{max-width:820px;margin:auto}
.clean .c-para{display:block}.clean .c-para aside{display:none}
.c-bottom{margin:22px 0}.c-draft{white-space:pre-wrap;overflow-wrap:anywhere;max-height:52vh;overflow:auto}
.c-content .c-ref{font-size:14px}.c-writer{scroll-margin-top:138px}.c-content .c-skip{display:none}
@media(max-width:980px){.c-shelf{grid-template-columns:minmax(0,1fr)}.c-set{padding:18px 21px}}
@media(max-width:890px){.c-content .c-skip{display:block}.c-read{padding:22px}.c-para{display:block}.c-para aside{margin:10px 0}.c-hero{padding:22px}.c-hero article{max-width:76%}.c-hero svg{right:-12%}}
@media(max-width:640px){.c-hero svg{display:none}.c-hero article{max-width:none}.c-nav{justify-content:space-between;gap:4px;margin:4px 0 13px}.c-nav button{font-size:14px}.c-slot>div:first-child{flex:1 1 100%}.c-top .tabs button{padding:6px 11px}.c-slot .flex{margin-top:4px}.c-hero{padding:18px}.c-top{margin-bottom:10px}.c-set{padding:16px}.c-set h2{font-size:21px}.c-content th,.c-content td{font-size:13px;padding:8px 5px}.c-read{padding:18px}.c-content .sheet p{font-size:16px}}
@media print{.c-hide,.c-nav,.c-writer,.c-skip,.c-bottom,.copyLink{display:none!important}.c-para,.c-evidence{break-inside:avoid}.c-content .table{overflow:visible}.c-content .panel{break-inside:auto}}
`
document.head.append(css)
const art=`<svg viewBox="0 0 370 240" aria-hidden="true" fill="none">
 <circle cx="219" cy="147" r="133" fill="#c5ded2"/><path d="M45 208h288" stroke="#639689" stroke-width="2"/>
 <g transform="translate(96 54) rotate(-11 64 80)"><rect x="-6" y="3" width="138" height="167" rx="5" fill="#184c4b"/><rect width="139" height="167" rx="4" fill="#fffcf3" stroke="#1a5650" stroke-width="2"/>
 <path d="M18 21h56M18 31h96M18 41h92M18 113h105M18 126h86M18 139h105" stroke="#85aba2" stroke-width="3"/>
 <path d="M25 98V74m19 24V61m19 37V70m19 28V55" stroke="#d47147" stroke-width="12"/></g>
 <g transform="translate(204 40) rotate(10 60 84)"><rect x="-4" y="4" width="128" height="170" rx="5" fill="#183e41"/><rect width="126" height="169" rx="4" fill="#fffaf1" stroke="#184c4b" stroke-width="2"/>
 <path d="M16 25h75M16 57h87M16 78h61M16 99h90M16 120h77M16 141h42" stroke="#94b3a8" stroke-width="3"/>
 <path d="M16 25h60" stroke="#195651" stroke-width="8"/><path d="M13 55h55" stroke="#fac598" stroke-width="10" opacity=".75"/><path d="M78 133l9 8 21-21" stroke="#d47147" stroke-width="5"/></g>
 <path d="M171 189l-3-26 39-124 17 5-39 124z" fill="#efa577" stroke="#19484a" stroke-width="2"/><path d="M168 163l17 5m-13 8 6 2m24-126 17 5" stroke="#19484a" stroke-width="3"/></svg>`
const languages={en:'英文個案',zh:'中文論述'}
const views={task:'題目作答',guide:'拆題取材',model:'範文細讀',review:'對照改寫'}
window.caseNames=[{"en": "暴雨預警與社區支援", "zh": "青年宿舍與配對儲蓄"}, {"en": "圖書館夜間取書", "zh": "公眾泳池的預約名額"}, {"en": "學生交通津貼審批", "zh": "渡輪碼頭的商業用途"}, {"en": "夜間接駁巴士", "zh": "學前康復服務的輪候資訊"}, {"en": "河道改善與工程取捨", "zh": "廢電器回收與巡查"}, {"en": "投訴處理與績效獎金", "zh": "樹木巡查與風險公開"}]
let sets,pending,filter='全部',num=0,lang='en',view='task'
const keyFor=(n,l)=>'C'+n+l
const id=()=>keyFor(num,lang)
const current=()=>sets[num-1][lang]
const progress=k=>S.done[k]?'已覆盤':S.draft[k]?.trim()?'有草稿':['quiz','r','plan','fix','what','lesson','first'].some(p=>S.notes[p+k]?.trim())?'練習中':''
const route=(n,l,v='task')=>`openPaper(${n},'${l}','${v}')`
const to=v=>route(num,lang,v)
const topic=(n,l)=>sets[n-1][l].topic
const levels=['全部','入門','進階','挑戰','有記錄']
function slot(n,l){
 const k=keyFor(n,l),s=progress(k)
 return `<div class="row c-slot"><div><small>${languages[l]}${s?'　·　'+s:''}</small><strong>${esc(topic(n,l))}</strong></div><div class="flex">${btn('讀範文',route(n,l,'model'),'link')}${btn(S.done[k]?'覆盤 →':S.draft[k]?.trim()?'續寫 →':'做題 →',route(n,l,S.done[k]?'review':'task'),'plain sm')}</div></div>`
}
function shelf(){
 const rows=sets.map(({skill,level,focus},i)=>{
  const n=i+1
  if(filter!=='全部'&&(filter==='有記錄'?!Object.keys(languages).some(l=>progress(keyFor(n,l))):filter!==level))return ''
  return `<section class="c-set"><div class="row"><h2><span class="c-id">${pad(n)}</span>${esc(skill)}</h2><span class="num">${esc(level)}</span></div><div class="sub">${esc(focus)}</div>${slot(n,'en')}${slot(n,'zh')}</section>`
 }).join('')
 const done=sets.reduce((s,_,i)=>s+['en','zh'].filter(l=>S.done[keyFor(i+1,l)]).length,0)
 const next=sets.findIndex((_,i)=>!S.done[keyFor(i+1,'en')]||!S.done[keyFor(i+1,'zh')])+1||1
 const recent=Studio.drafts().find(k=>k.startsWith('C')&&!S.done[k])
 const start=recent?btn('續寫第 '+pad(+recent[1])+' 套'+(recent.endsWith('en')?'英文':'中文')+' →',route(+recent[1],recent.slice(2))):btn('進入第 '+pad(next)+' 套 →',route(next,S.done[keyFor(next,'en')]?'zh':'en'))
 return `<div class="c-hero">${art}<article><div class="eyebrow">JRE　／　模擬試卷　·　已覆盤 ${done} / ${sets.length*2} 題</div>
 <h1>個案分析與政策寫作</h1><p>每套一題英文、一題中文，附完整範文和逐段批註。先用 15 分鐘寫一段，或開啟 180 分鐘計時，一口氣完成兩題。</p>
 <div class="flex">${start}${btn('每週三小時怎樣用','caseHelp()','plain')}</div></article></div>
 <div class="tabs">${levels.map((v,i)=>btn(v,`caseFilter(${i})`,filter===v?'sel':'')).join('')}</div>
 <div class="c-shelf">${rows||'<p class="sub">未有練習記錄。選「全部」開始第一題，草稿會保留在這個瀏覽器。</p>'}</div>
 <p class="sub c-bottom">全部為自擬練習。英文個案和數據屬虛構，中文題配有香港政府資料供練習取材。範文展示一種可辯護的立場，篇幅和分段由研習室自訂。　${link('https://www.csb.gov.hk/tc_chi/recruit/exammat/353.html','官方考試說明')}</p>`
}
window.caseFilter=i=>{filter=levels[i];render()}
window.caseHelp=()=>pop('每週三小時的練法',`<h3>第一次做題</h3>
 <p>先用 15 分鐘讀英文題。圈出主管要你決定的事，在表格旁寫清楚分母和單位。用 50 分鐘寫完，再用 15 分鐘看拆題，比較自己漏了哪個限制。</p>
 <p>中文用 15 分鐘擬大綱，45 分鐘成文。從兩則資料選一個數字，寫明它能支持哪一步、還不能證明甚麼。</p>
 <p>最後 40 分鐘才讀兩篇範文。各找一段你最想改的地方，關掉批註，用自己的話回答追問，再把新版本留在「對照改寫」。</p>
 <h3>考前整卷練習</h3><p>另選一套未看過的題，兩題共用 180 分鐘。自行分配時間，完成前先不看拆題、資料卡和範文。所有分段時間只供練習參考。</p>
 <p>草稿保存在目前的瀏覽器。換機前到「覆盤」下載整份學習記錄，或在題內下載單題筆記。</p>`)


function sources(q,explain){
 return q.sources.map(([key,label,fact,how,url],i)=>`<section class="c-evidence">
 <div class="c-label">資料 ${i+1}　／　${esc(label)}</div><p>${esc(fact)}</p>
 ${explain?block('<b>取材界線</b>　'+esc(how)):''}
 <div class="c-ref">${link(url,'官方原文')}　${key.startsWith('P')?link('./press/?id='+key,'公報庫中英對照'):''}</div></section>`).join('')
}
function files(q){
 const [headers,...rows]=q.table
 return `<div lang="en"><h2>${esc(q.title)}</h2><p>You are an executive officer in the ${esc(q.office)}. ${esc(q.task)}</p>
 <h3>File A　／　Figures</h3><p>${esc(q.lead)}</p><div class="table" tabindex="0" aria-label="File A"><table><thead><tr>${headers.map(t=>'<th scope="col">'+esc(t)+'</th>').join('')}</tr></thead>
 <tbody>${rows.map(r=>'<tr>'+r.map(t=>'<td>'+esc(t)+'</td>').join('')+'</tr>').join('')}</tbody></table></div>
 <h3>File B　／　Field notes</h3><p>${esc(q.b)}</p><h3>File C　／　Decision brief</h3><p>${esc(q.c)}</p></div>`
}
const question=q=>`<h2>${esc(q.title)}</h2><p>${esc(q.task)}</p>`
function task(q){
 const k=id(),en=lang==='en'
 return `<div class="work"><section class="sheet"><div class="eyebrow">${en?'英文個案　／　虛構機構及數據':'中文政策論述　／　自擬議題'}</div>
 ${btn('跳至答卷 ↓',"$('caseWriter').scrollIntoView()",'link c-skip')}<div class="gap c-skip"></div>
 ${en?files(q):question(q)+details('練習用資料卡　／　閉卷模擬時先不看',sources(q,false))}
 <div class="gap"></div>${btn('列印本題','window.print()','plain sm')}</section>
 <aside class="panel writer sticky c-writer" id="caseWriter">
 <div class="row"><b id="clock"></b><div class="flex"><button id="pause" class="btn sm" onclick="startClock()">開始計時</button><button id="stop" onclick="endClock()" class="link">結束</button></div></div>
 <small id="tiptime"></small><div class="row"><h3>我的答卷</h3><small id="caseCount">${count(S.draft[k]||'',lang)}</small></div>
 <textarea lang="${lang}" spellcheck="false" class="answer" id="caseAnswer" aria-label="我的答卷" oninput="caseType(this.value)" placeholder="${en?'Write your discussion paper here…':'在這裏寫下你的立場和論據……'}">${esc(S.draft[k])}</textarea>
 <div class="flex">${btn('拆題取材 →',to('guide'),'btn sm')}${btn('存下初稿','caseKeep()','plain sm')}${btn('下載答卷','caseSave(false)','plain sm')}</div>
 <small>自動儲存在此瀏覽器。切換中英文不會重設計時。${S.notes['first'+k]?'已保留一份初稿。':''}</small></aside></div>`
}
window.caseType=value=>{
 S.draft[id()]=value;Studio.changed(id())
 if(S.done[id()])delete S.done[id()]
 saved()
 $('caseCount').textContent=count(value,lang)
}
window.caseKeep=()=>{
 const k=id()
 if(!S.draft[k]?.trim())return tell('先寫下一段，再保留初稿。')
 if(S.notes['first'+k]&&!confirm('以目前答卷取代上次保留的初稿？'))return
 S.notes['first'+k]=S.draft[k];saved()
 tell(storageOK?'初稿已保留，可在「對照改寫」查看。':'請下載答卷，瀏覽器無法儲存。')
}
function quiz(q){
 const [prompt,a,b,c,correct,why]=q.quiz
 const pick=S.notes['quiz'+id()],ok=String(correct)===pick
 const choices=[a,b,c].map((s,i)=>`<button class="c-option ${String(i)===pick?'sel':''}" aria-pressed="${String(i)===pick}" onclick="casePick(${i})"><b>${'ABC'[i]}</b>${esc(s)}</button>`).join('')
 return `<div class="eyebrow">先做一個判斷</div><h2>${esc(prompt)}</h2>${choices}<div aria-live="polite">${pick!=null?block('<b>'+(ok?'答對了。':'再試一次。正確選項是 '+ 'ABC'[correct]+'。')+'</b> '+esc(why),ok?'block':'hint'):''}</div>`
}
window.casePick=i=>{S.notes['quiz'+id()]=String(i);saved();$('caseQuiz').innerHTML=quiz(current());$('caseQuiz').querySelector('[aria-pressed=true]').focus({preventScroll:true})}
function improve(q){
 const [weak,better,why]=q.fix
 return `<div class="eyebrow">一句改好</div><h2>讓證據支持判斷</h2><div class="hint"><b>原句</b><p lang="${lang}">${esc(weak)}</p></div>
 <label for="caseFix">試改一次，再看示範</label>${note('fix'+id(),'我會怎樣改這一句？',3).replace('<textarea','<textarea id="caseFix"')}
 ${details('展開改寫和理由',`<p class="c-prose" lang="${lang}">${esc(better)}</p>${block(esc(why))}`)}`
}
function lesson(q){
 const [theme,example,other,why]=q.lesson,en=lang==='en'
 return `<section class="panel"><div class="eyebrow">${en?'句式遷移　／　用同一種寫法談另一件事':'取材練習　／　一份資料，兩種立場'}</div>
 <h2>${esc(theme)}</h2><h3 class="c-label">${en?'本題例句':'支持一方可以這樣寫'}</h3><div lang="${lang}"><p>${esc(example)}</p></div>
 <h3 class="c-label">${en?'換個議題':'有保留的一方可以這樣寫'}</h3><div lang="${lang}"><p>${esc(other)}</p></div>
 ${block(esc(why))}${note('lesson'+id(),en?'換用另一組數據，試寫一句英文。':'試換一個立場，寫兩句論證。',3)}</section>`
}
function guideView(q){
 const use=lang==='en'?`<h2>把三份資料連起來</h2>${q.plan.map((s,i)=>`<div class="c-evidence"><b class="c-label">${['01　先算甚麼','02　留意限制','03　作出建議'][i]}</b><p>${esc(s)}</p></div>`).join('')}${details('對照英文題目與原表',files(q))}`:
 `<h2>哪一項資料值得寫？</h2>${sources(q,true)}<h3>試按這三步搭建論證</h3><ol>${q.plan.map(s=>'<li>'+esc(s)+'</li>').join('')}</ol>${details('回看題目',question(q))}`
 return `<div class="pair"><div><section class="panel" id="caseQuiz">${quiz(q)}</section><section class="panel">${improve(q)}</section>${lesson(q)}</div>
 <section class="panel"><div class="eyebrow">取材示例　／　${esc(sets[num-1].skill)}</div>${use}
 <h3>我的三句提綱</h3>${note('plan'+id(),'我支持甚麼？哪個數字最有用？甚麼情況會令我改變立場？',4)}
 <div class="flex">${btn('回去作答',to('task'),'plain sm')}${btn('讀完整範文 →',to('model'),'btn sm')}</div></section></div>`
}
function prose(q,notes){
 return q.paras.map(([head,text,why],i)=>`<section class="c-para"><div lang="${lang}">${lang==='en'?'<h3>'+esc(head)+'</h3>':''}<p class="c-prose">${esc(text)}</p></div>
 ${notes?`<aside><b>${pad(i+1)}　${lang==='en'?'寫法':esc(head)}</b>${esc(why)}</aside>`:''}</section>`).join('')
}
function modelView(q){
 return `<div class="row head"><span class="sub">自擬範文　·　正文 ${count(q.paras.map(r=>r[1]).join(' '),lang)}　·　立場及篇幅僅供參考</span>
 <div class="flex"><label class="tick c-hide"><input type="checkbox" checked onchange="$('caseModel').classList.toggle('clean',!this.checked)">逐段批註</label>
 ${btn('下載研習筆記','caseSave(true)','plain sm')}${btn('列印','window.print()','plain sm')}</div></div>
 <article class="panel c-read" id="caseModel"><div class="eyebrow">${lang==='en'?'DISCUSSION PAPER':'政策論述'}　／　${pad(num)}</div>
 <h2 lang="${lang}">${esc(q.modelTitle)}</h2>${prose(q,true)}</article>
 <div class="row c-bottom">${btn('← 拆題與取材',to('guide'),'plain')}${btn('對照改寫 →',to('review'))}</div>`
}
function review(q){
 const k=id(),draft=S.draft[k]||'',first=S.notes['first'+k]
 return `<div class="pair"><section class="panel"><div class="row"><h2>我的答卷</h2>${btn('修改答卷',to('task'),'plain sm')}</div><div class="gap"></div>
 ${draft.trim()?`<div class="c-draft">${esc(draft)}</div>`:'<p class="sub">還未寫答卷。也可以先做下方的變式題。</p>'}
 ${first?details('看保留的初稿',`<div class="c-draft">${esc(first)}</div>`):''}
 <h3>選一段重寫</h3><p class="sub">保留自己的立場，補回一個關鍵推論或限制。</p>${note('r'+k,'重寫一段，或寫下你不同意範文的理由。',5)}</section>
 <section class="panel"><div class="eyebrow">範文對照</div><h2>${esc(q.modelTitle)}</h2>
 ${q.paras.map(([label,s,why],i)=>details(pad(i+1)+'　'+esc(label),`<p class="c-prose" lang="${lang}">${esc(s)}</p>${block(esc(why))}`)).join('')}
 <div class="split"><div class="eyebrow">變式題　／　換一個條件</div><b>${esc(q.transfer[0])}</b>
 ${note('what'+k,'我的判斷會改變嗎？寫兩句解釋。',3)}${details('看看另一種推論',esc(q.transfer[1]))}</div></section></div>
 <div class="row c-bottom"><div class="flex">${btn(S.done[k]?'已覆盤 ✓　撤銷':'標記已覆盤','caseDone()')}${btn('下載研習筆記','caseSave(true)','plain')}</div>
 ${btn('同套'+languages[lang==='en'?'zh':'en']+' →',route(num,lang==='en'?'zh':'en'),'link')}</div>`
}
window.caseDone=()=>{
 const k=id()
 if(!S.done[k]&&![S.notes['r'+k],S.notes['what'+k]].some(s=>s?.trim()))return tell('先寫一段修訂，或回答變式題。')
 S.done[k]=!S.done[k];saved();render()
 tell(S.done[k]?'已記錄這題的覆盤進度。':'已撤銷完成標記，筆記仍會保留。')
}


window.caseSave=full=>{
 const q=current(),k=id()
 const lines=['# JRE 自擬練習 '+pad(num)+'　'+languages[lang]+'　'+q.topic,q.title,q.task]
 if(lang==='en'){
  const line=r=>'| '+r.join(' | ')+' |'
  lines.push('Executive officer · '+q.office,'## File A',q.lead,[line(q.table[0]),line(q.table[0].map(()=> '---')),...q.table.slice(1).map(line)].join('\n'),'## File B',q.b,'## File C',q.c)
 }
 const notes=(key,title)=>{if(S.notes[key+k])lines.push('## '+title,S.notes[key+k])}
 notes('first','初稿')
 lines.push('## 目前答卷',S.draft[k]||'（未作答）')
 if(full){
  if(q.sources)for(const [,label,fact,how,url] of q.sources)lines.push('## ['+label+']('+url+')',fact,how)
  lines.push('## 拆題',...q.plan,'## 判斷題',q.quiz[0],...q.quiz.slice(1,4).map((a,i)=>'ABC'[i]+'　'+a),'參考答案　'+'ABC'[q.quiz[4]]+'　'+q.quiz[5])
  notes('plan','我的提綱')
  lines.push('## '+q.lesson[0],...q.lesson.slice(1));notes('lesson','我的仿寫')
  lines.push('## 原句',q.fix[0]);notes('fix','我的改句')
  lines.push('## 改寫示範',...q.fix.slice(1),'## 自擬範文　'+q.modelTitle)
  q.paras.forEach(([label,p,why])=>lines.push('### '+label,p,'> '+why))
  notes('r','我的修訂')
  lines.push('## 變式題',q.transfer[0]);notes('what','我的回答')
  lines.push('## 推論示例',q.transfer[1])
 }
 download('JRE-'+k+'-'+q.topic+(full?'-研習筆記':'-答卷')+'.md',lines.join('\n\n'))
}
function detail(){
 const q=current()
 return `<section class="c-content">
 <div class="c-top"><div class="row"><div class="flex">${btn('← 返回題庫','Studio.backToList()','link')}<small>第 ${pad(num)} 套　·　${esc(sets[num-1].level)}</small></div>
 <div class="tabs">${Object.entries(languages).map(([l,label])=>btn(label,route(num,l,'task'),lang===l?'sel':'')).join('')}</div></div>
 <h1>${esc(q.topic)}</h1></div>
 <div class="c-nav">${Object.entries(views).map(([k,name])=>btn(name,to(k),view===k?'current':'')).join('')}</div>
 ${({task,guide:guideView,model:modelView,review})[view](q)}</section>`
}
function readRoute(){
 const found=/^#cases\/([1-9]\d?)\/(en|zh)\/(task|guide|model|review)$/.exec(location.hash)
 num=found&&+found[1]<=sets.length?+found[1]:0
 lang=num?found[2]:'en';view=num?found[3]:'task'
 window.caseNumber=num;window.caseLanguage=lang
 if(num&&S.timer?.caseId===num&&S.timer.l!==lang){S.timer.l=lang;saved()}
}
window.caseShelf=()=>{
 if(!sets)return '<div id="caseWait" role="status">正在打開題庫…</div>'
 readRoute()
 return num?detail():shelf()
}
window.openPaper=(n,l='en',v='task')=>{

 const h=n?`#cases/${n}/${l}/${v}`:'#cases'
 go('cases',w,mode,mock,h)
}
window.studyCases=()=>{
 if(sets)return Promise.resolve(sets)
 if(!pending)pending=fetch('./data/cases.json').then(res=>{if(!res.ok)throw Error();return res.json()}).then(data=>{
  if(!Array.isArray(data)||!data.length)throw Error()
  return sets=data
 }).finally(()=>{pending=null})
 return pending
}
window.mountCases=()=>{
 if(page!=='cases'||sets)return
 const waiting=$('caseWait')
 window.studyCases().then(()=>{
  if(waiting&&$('caseWait')===waiting)render()
 }).catch(()=>{
  if(waiting&&$('caseWait')===waiting)waiting.innerHTML='暫時未能打開題庫。　'+btn('重試','mountCases()','plain sm')
 })
}
})()
