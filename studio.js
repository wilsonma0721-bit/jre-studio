/* Shared navigation, study dashboard and quick search. All personal state stays in S. */
const Studio=(()=>{
'use strict'
const glyphs={
 home:'M3 10.5 12 3l9 7.5V21h-6v-7H9v7H3z',
 cases:'M12 6Q8 3 2 5v15q6-2 10 1 4-3 10-1V5q-6-2-10 1v15',
 fresh:'M5 19V4h16v15q0 2-2 2H5q-2 0-2-2V9M9 8h8M9 12h3v4H9zM15 12h2m-2 4h2',
 write:'m4 15 12-12a2 2 0 0 1 3 0l2 2a2 2 0 0 1 0 3L9 20l-6 1zM14 5l5 5M4 15l5 5',
 drill:'M3 3v18h18M8 16v-6m5 6V5m5 11v-3',
 topics:'M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5',
 vocab:'M5 5h15v16H5zM9 2h12M9 10h7m-7 4h4',
 log:'M3 12a9 9 0 1 0 9-9M3 8V4m0 4h4M12 7v5l3 2',
 library:'M3 20h18M5 17V9m5 8V9m4 8V9m5 8V9M2 7l10-5 10 5z',
 more:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0zm-2 5 6 6',
 time:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 7v5l3 2',
 arrow:'M4 12h16m-6-6 6 6-6 6',chev:'m9 5 7 7-7 7',down:'m6 9 6 6 6-6',
 ext:'M6 18 18 6M6 6h12v12',check:'m4 12 5 5L20 6',
 backup:'M4 15v5h16v-5M12 3v12m-5-5 5 5 5-5',
 help:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M9 9a3 3 0 1 1 4 3c-1 .5-1 1-1 2m0 3h.01',
 close:'M5 5l14 14M5 19 19 5',flag:'M5 22V4q4-3 8-1t7 0v10q-3 2-7 0t-8 1'
}
const icon=(name,size=20)=>`<svg class="glyph" width="${size}" height="${size}" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${glyphs[name]}"/></svg>`
const times=[20,30,65,45,20]
const labels=['英文讀表','政策查證','英文個案','中文論述','對照改寫']
const mainNav=['home','fresh','cases','log','more']
const destinations={...nav,more:'更多'}
const deckPages=['search','dir','audit','other','sources']
const href=(p,j,l,m,h)=>{
 if(p==='home')return ''
 if(p==='cases')return h||'#cases'
 if(p==='fresh')return '#fresh'
 if(p==='library')return '#library/'+libraryTab
 return '#'+p+'/'+(j+1)+(p==='write'?'/'+l+(m?'/mock':''):'')
}
let restoring=false,caseScroll=0,frame=0
function record(p,j,l,m,h){
 cancelAnimationFrame(frame)
 if(restoring)return
 const target=href(p,j,l,m,h)
 if(location.hash===target){if(history.state?.w!==j)history.replaceState({w:j},'');return}
 if(location.hash==='#cases')caseScroll=scrollY
 const state={...history.state,top:scrollY,w}
 history.replaceState(state,'')
 history.pushState({w:j},'',location.pathname+location.search+target)
}
function restore(){
 const h=location.hash,p=h.slice(1).split('/')
 const a=history.state?.w
 const j=Number.isInteger(a)&&a>=0&&a<T.length?a:w
 restoring=true
 try{
  if(/^#cases(\/[1-9]\d?\/(en|zh)\/(task|guide|model|review))?$/.test(h))go('cases',j)
  else if(h==='#fresh')go('fresh',j)
  else if(p[0]==='library'){libraryTab=deckPages.includes(p[1])?p[1]:'search';go('library',j)}
  else if(/^(drill|topics|write|vocab|log)$/.test(p[0]))go(p[0],/^[1-8]$/.test(p[1])?+p[1]-1:j,p[2]==='zh'?'zh':'en',p[3]==='mock')
  else go('home',j)
 }finally{restoring=false}
 returnTop(history.state?.top||0)
}
function returnTop(y){
 cancelAnimationFrame(frame)
 if(!(y>0))return
 let n=0
 function ready(){
  if(($('caseWait')||$('pendingTab')||($('live')&&!$('freshResults')))&&++n<180){frame=requestAnimationFrame(ready);return}
  scrollTo(0,y)
 }
 frame=requestAnimationFrame(ready)
}
function backToList(){openPaper(0);returnTop(caseScroll)}
function setup(){
 history.scrollRestoration='manual'
 addEventListener('popstate',restore)
 addEventListener('keydown',e=>{
  if((e.metaKey||e.ctrlKey)&&!e.altKey&&e.key.toLowerCase()==='k'){
   e.preventDefault()
   if($('jumpQuery'))$('jumpQuery').focus()
   else if(!$('dialog').open)quickFind()
  }
 })
 $('dialog').addEventListener('close',()=>{if(!$('dialog').open)delete $('dialog').dataset.tool})
 restore()
}
function navButton(p,dock=false){
 const isMore=p==='more',current=isMore?!mainNav.includes(page):page===p
 return `<button ${current?'aria-current="page" class="on"':''} onclick="${isMore?'Studio.more()':p==='write'?`go('write',w,mode,false)`:`go('${p}')`}">${dock?icon(p,21):''}${destinations[p]}</button>`
}
function navView(){
 document.body.dataset.page=page
 $('main').dataset.page=page
 $('nav').innerHTML=Object.keys(nav).map(p=>navButton(p)).join('')
 $('dock').innerHTML=mainNav.map(p=>navButton(p,true)).join('')
 document.title=(page==='cases'&&$('main').querySelector('.c-top h1')?.textContent||nav[page])+' · JRE 研習室'

}
function tool(title,content,name){
 pop(title,content)
 $('dialog').dataset.tool=name
}
function more(){
 const items=[['topics','議題研習'],['drill','英文讀表'],['write','雙語寫作'],['vocab','政策詞庫'],['library','資料庫']]
 tool('更多研習工具',`<div class="more-list">${items.map(([p,title])=>btn(icon(p,22)+title,`go('${p}',w,mode,false)`,p===page?'here':'')).join('')}
 <a href="./press/">${icon('fresh',22)}全年公報庫</a></div><div class="menu-row">${btn(icon('help')+'研習指南','guide()','') }${btn(icon('backup')+'下載學習備份','backup()','')}</div>`,'more')
}
function weeks(){
 tool('選擇研習週次',`<div class="weekMenu">${T.map((t,j)=>btn(`<span>${pad(j+1)}</span><span><b>${t.h[0]}</b><small>${t.h[2]}</small></span><small>${completed(j)} / 5</small>${icon(j===w?'check':'chev',17)}`,`go('home',${j})`,j===w?'here':'')).join('')}</div>`,'weeks')
}
const draftID=/^(?:C[1-6]|[MP][0-7])(?:zh|en)$/
function changed(k){
 if(!S.written||typeof S.written!=='object'||Array.isArray(S.written))S.written={}
 S.written[k]=Date.now()
}
function drafts(){
 return Object.keys(S.draft).reverse().filter(k=>draftID.test(k)&&S.draft[k]?.trim()).sort((a,b)=>(Number(S.written?.[b])||0)-(Number(S.written?.[a])||0))
}
function draftInfo(k){
 const type=k[0],n=+k[1],l=k.slice(2),en=l==='en',c=type==='C',m=type==='M'
 const label=(c?'題庫 '+pad(n):m?'模考 '+pad(n+1):'第 '+(n+1)+' 週')+' · '+(en?'英文':'中文')
 const topic=c?window.caseNames?.[n-1]?.[l]:(en?T[n].role[0]:paper(l,n,m).h[0])
 const action=c?`openPaper(${n},'${l}')`:`go('write',${n},'${l}',${m})`
 return {label,topic,action,reviewed:c?S.done[k]:!m&&S.done[n+'-'+(en?2:3)],size:count(S.draft[k],l).replace(' 字符（含標點）',' 字（含標點）')}
}
function resumePanel(){
 const k=drafts().find(k=>!draftInfo(k).reviewed)
 if(!k)return ''
 const r=draftInfo(k)
 return btn(`<span class="ink-icon">${icon('write')}</span><span><small>續寫草稿　·　${r.label}</small><strong>${esc(r.topic||r.size)}</strong></span>${icon('arrow')}`,r.action,'resumePanel')
}
function records(){
 const work=drafts(),news=Object.keys(S.news||{}).filter(id=>['cn','ev','en'].some(p=>S.notes[p+id]?.trim())).length
 const reviewed=Object.keys(S.done).filter(k=>/^C[1-6](en|zh)$/.test(k)&&S.done[k]).length
 return `<section class="panel recordPanel"><div class="row"><h2>我的答卷 <small>${work.length} 份</small></h2>
 <div class="flex">${btn('題庫覆盤 '+reviewed+' / 12',"go('cases')",'plain sm')}${btn('時事筆記 '+news,"go('fresh');pickSource('saved')",'plain sm')}${btn(icon('backup',16)+'下載學習備份','backup()','btn sm')}</div></div>
 ${work.length?`<p class="sub">最近編輯的答卷排在前面，草稿只保存在這個瀏覽器。</p><div class="workList">${work.map(k=>{
  const r=draftInfo(k)
  return btn(`<span><small>${r.label}　·　${r.size}</small><b>${esc(r.topic||r.label)}</b></span>${r.reviewed?'查看':'續寫'}${icon('chev',16)}`,r.action,'')
 }).join('')}</div>`:'<p class="sub">開始寫作後，八週練習、模考和題庫的答卷會集中在這裏。</p>'}</section>`
}
function dashboard(t,n,f,li){
 const mins=times.reduce((sum,m,i)=>sum+(S.done[w+'-'+i]?0:m),0)
 const started=f===0?(S.tries[w]?.n||S.notes['d'+w]?.trim()):f===1?S.notes['e'+w]?.trim():f===4?['en','zh'].some(l=>S.notes['r'+key(l,w,false)]?.trim()):S.draft[key(f===2?'en':'zh',w,false)]?.trim()
 const primary=f<0?btn((w<7?'進入下一週':'查看八週成果')+icon('arrow',18),w<7?`go('home',${w+1})`:"go('log')"):
 btn(`${started?'繼續':'開始'}${labels[f]}${icon('arrow',17)}`,`next(${f})`)
 const [line1,...line2]=t.h[1].split('，')
 return `<section class="harbour">
 <div class="vista" aria-hidden="true"></div><article>
 <div class="weekTop">${btn('第 '+pad(w+1)+' 週　'+t.h[0]+icon('down',15),'Studio.weeks()','weekChoice')}<span>共 8 週</span></div>
 <h1>${line1}，<br>${line2.join('，')}</h1>
 <p>本週目標　${t.h[2]}</p>
 <div class="flex">${primary}${btn('模擬題與範文',"go('cases')",'plain')}</div></article></section>
 ${resumePanel()}
 <div class="study-grid"><section class="panel plan">
 <div class="row"><div><div class="eyebrow">每週三小時</div><h2>本週練習</h2></div><div class="plan-stats"><b>${n} / 5 項</b><small>${mins?'預計尚需 '+mins+' 分鐘':'本週已完成'}</small></div></div>
 <div class="segments">${times.map((m,i)=>`<i class="${S.done[w+'-'+i]?'checked':f===i?'next':''}"></i>`).join('')}</div>
 <div class="steps">${li.map(([title,copy,minutes],i)=>{
  const done=S.done[w+'-'+i]
  return `<button class="step" onclick="next(${i})"><i class="${done?'done':f===i?'active':''}">${done?icon('check',19):pad(i+1)}</i><span><strong>${title}${done?'<small class="sr-only">已完成</small>':''}</strong><small>${copy}</small></span><em>${minutes} 分鐘</em>${icon('chev',16)}</button>`
 }).join('')}</div></section>
 <aside class="rail"><div id="headline"><div class="panel waiting" role="status">正在讀取本期時事…</div></div>
 <section class="panel examBoard"><div class="eyebrow">雙語模擬試卷</div><h2>個案分析與範文</h2><p>6 套獨立試卷，逐段分析中英文寫法。</p><div class="flex">${btn('六套新題與範文 →',"go('cases')",'plain sm')}${btn('八週模考','mockMenu()','link sm')}</div></section>
 <a href="./press/" class="archiveLink">${icon('library')}全年公報庫 ${icon('ext',18)}</a></aside></div>
 <div class="source-row"><section class="panel datum"><div class="eyebrow">本週數據　／　香港政府新聞公報</div><div class="big">${esc(t.fig[0])}</div><p>${esc(t.fig[1])}</p>${btn('核對數字和來源 →',"go('topics')",'link')}</section>
 <section class="panel evidence"><div class="eyebrow">政策資料庫</div><h2>從一則公報追查政策原文</h2><p>查閱施政報告、財政預算案、審計報告與公眾諮詢。</p><div class="flex">${btn('本週資料 →',"showDir(jumpTerms[w])",'btn sm')}${btn('瀏覽政策索引',"showDir('')",'plain sm')}</div></section></div>
 <div class="row section"><h2>八週進度</h2>${btn('查看覆盤記錄',"go('log')",'link')}</div><div class="cols weekGrid">${T.map((t,j)=>`<button class="panel ${j===w?'tint':''}" onclick="go('home',${j})"><small>W${pad(j+1)}　·　${completed(j)} / 5 項</small><h3>${t.h[0]}</h3><div class="desc">${t.h[2]}</div></button>`).join('')}</div>`
}

let choices=[],newsRows,caseRows,loadFailed=false
const terms=str=>str.normalize('NFKC').toLowerCase().trim().split(/\s+/).filter(Boolean)
function quickFind(){
 tool('搜尋研習室',`<div class="search-field">${icon('search')}<input type="search" id="jumpQuery" aria-label="搜尋研習室" placeholder="輸入議題、試題或政府文件標題" autocomplete="off"></div><div id="jumpHits"></div>`,'search')
 if(!caseRows?.length)caseRows=null
 loadFailed=false
 const input=$('jumpQuery')
 input.oninput=e=>{if(!e.isComposing)find()}
 input.oncompositionend=find
 input.focus()
 input.onkeydown=e=>{
  if(e.isComposing)return
  if(e.key==='Enter'&&choices.length){e.preventDefault();choose(0)}
  if(e.key==='ArrowDown'){e.preventDefault();$('jumpHits').querySelector('button')?.focus()}
 }
 $('jumpHits').onkeydown=e=>{
  if(!['ArrowDown','ArrowUp'].includes(e.key))return
  const buttons=[...$('jumpHits').querySelectorAll('button')]
  const i=buttons.indexOf(e.target)+(e.key==='ArrowDown'?1:-1)
  e.preventDefault()
  ;(i<0?input:buttons[i])?.focus()
 }
 find()
}
function find(){
 if(!$('jumpQuery')||!$('dialog').open)return
 const root=$('jumpHits')
 if(root.contains(document.activeElement))return
 const parts=terms($('jumpQuery').value),groups=[]
 const match=str=>{const text=str.normalize('NFKC').toLowerCase();return parts.every(x=>text.includes(x))}
 choices=[]
 function item(label,title,run,date=''){
  const i=choices.push(run)-1
  return btn(`<small>${esc(label)}${date?`<time>${esc(date)}</time>`:''}</small><span>${esc(title)}</span>${icon('chev',15)}`,`Studio.choose(${i})`,'jumpResult')
 }
 if(!parts.length){
  groups.push('<h3>快速前往</h3>')
  for(const k of drafts().slice(0,2)){const d=draftInfo(k);groups.push(item('續寫',d.label+'　'+d.topic,()=>openDraft(k)))}
  groups.push(item('題庫','模擬題與逐段範文',()=>go('cases')),item('時事','我的時事筆記',()=>{go('fresh');pickSource('saved')}),item('學習記錄','所有草稿與備份',()=>go('log')),
   item('資料庫','政策文件索引',()=>showDir('')),item('公報','搜尋全年公報庫',()=>location.assign('./press/')))
 }else{
  if(!caseRows&&!loadingCases)loadCases()
  if(!newsRows&&!loadingNews&&!loadFailed)loadNews()
  Object.entries(nav).filter(([id,label])=>match(label)).forEach(([id,label])=>groups.push(item('前往',label,()=>go(id))))
  T.forEach((t,i)=>{
   if(match(t.h.join(' ')+' '+t.role[0]))groups.push(item('第 '+(i+1)+' 週',t.h[0]+'　'+t.h[1],()=>go('topics',i)))
  })
  caseRows?.forEach((pair,i)=>['en','zh'].forEach(l=>{
   const q=pair[l]
   if(match([pair.skill,pair.level,q.title,q.topic,q.modelTitle,l==='zh'?'中文論述':'英文個案','範文'].join(' '))){
    const v=parts.includes('範文')?'model':'task'
    groups.push(item('題庫 '+pad(i+1)+' · '+(l==='zh'?'中':'英'),q.topic,()=>openPaper(i+1,l,v)))
   }
  }))
  const names=['政府公報','施政報告','財政預算案','審計署','立法會']
  if(newsRows){
   const news=newsRows.filter(r=>match([r.t,r.et,r.id,r.n,names[r.k],...r.tags].join(' ')))
   if(news.length){
    groups.push(`<h3>時事與政府資料　<small>${news.length.toLocaleString()} 項</small></h3>`)
    for(const r of news.slice(0,7)){
     const caption=r.k===4&&r.n?.startsWith('文件上架')?r.t+' · '+r.n.replace(/^文件上架\s*·\s*/,''):r.t
     groups.push(item(names[r.k],caption,()=>newsTask(r.id),r.d))
    }
    if(news.length>7)groups.push(item('所有結果','到時事頁查看全部 '+news.length.toLocaleString()+' 項',()=>window.searchNews(parts.join(' '))))
   }
  }else groups.push(loadFailed?btn('時事索引未能載入，按此重試','Studio.retrySearch()','link'):'<p class="sub">正在讀取政府資料索引…</p>')
  if(!choices.length&&newsRows&&caseRows)groups.push('<p>沒有相符標題。可試用較短的關鍵詞，或到全年公報庫查正文。</p>')
  groups.push(item('公報庫','搜尋全年公報「'+parts.join(' ')+'」',()=>location.assign('./press/?q='+encodeURIComponent(parts.join(' ')))))
 }
 root.innerHTML=groups.join('')
 root.scrollTop=0
}
let loadingNews,loadingCases
function loadNews(){
 loadFailed=false
 loadingNews=window.studySources().then(list=>{newsRows=list}).catch(()=>{loadFailed=true}).finally(()=>{loadingNews=null;find()})
}
function loadCases(){
 loadingCases=window.studyCases().then(p=>{caseRows=p}).catch(()=>{caseRows=[]}).finally(()=>{loadingCases=null;find()})
}
function openDraft(k){
 if(!draftID.test(k))return
 const n=+k[1],l=k.slice(2)
 if(k[0]==='C')openPaper(n,l)
 else go('write',n,l,k[0]==='M')
}
function choose(i){
 const fn=choices[i]
 if(fn){closeD();fn()}
}
return {navView,setup,record,backToList,weeks,more,changed,records,drafts,dashboard,icon,choose,quickFind,retrySearch:()=>{$('jumpQuery').focus();loadNews()}}
})()
