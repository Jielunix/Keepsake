const $ = selector => document.querySelector(selector)
const escapeText = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const icons = {
  settings:'<path d="M4 7h6m4 0h6M4 17h10m4 0h2"/><circle cx="11" cy="7" r="2.5"/><circle cx="16" cy="17" r="2.5"/>',
  find:'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
  favorite:'<path d="m12 2 3 6.5 7 .9-5.2 5 .9 7L12 18l-6 3.4 1-7-5-5 7-.9Z"/>',
  play:'<path d="M6 3v18l14-9Z"/>', close:'<path d="m6 6 12 12M6 18 18 6"/>',
  share:'<path d="M12 15V2m-5 5 5-5 5 5M5 10H3v11h18V10h-2"/>',
  back:'<path d="m14 6-6 6 6 6"/>', next:'<path d="m10 6 6 6-6 6"/>'
}
const icon=(name,solid=false,size=20)=>`<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" fill="${solid?'currentColor':'none'}">${icons[name]}</svg>`
const dialog=$('dialog')
const token=location.hash.slice(1)
let selectedId, tray=[], state, replays=false, future=false, starred=false, timer, checkTimer, refreshDue=false
const dateLabel=day=>new Date(day+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})
const periodLabel=p=>p.length===4?p:new Date(p+'-01T12:00:00').toLocaleDateString('en-US',{month:'long',year:'numeric'})
const moments=p=>state.items.filter(m=>m.day.startsWith(p)).reverse()
const total=n=>n+' achievement'+(n===1?'':'s')
const badge=m=>`<span class="patch">${illustration(m)}</span>`
function toast(msg){
  clearTimeout(timer)
  const el=$('#toast')
  ;(dialog.open?dialog:document.body).append(el)
  el.textContent=msg
  timer=setTimeout(()=>el.textContent='',4500)
}
async function update(body={}){
  try{
    const res=await fetch('/gallery',{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'application/json'},body:JSON.stringify(body)})
    if(!res.ok) throw Error(res.status===400?'Check your changes and try again.':'Reopen the gallery using the link in your terminal.')
    const next=await res.json()
    if(body.action==='observations'||body.action==='evidence')return next
    if(body.action==='status'){
      if($('#scan-status')){
        state.history=next.history
        $('#scan-status').textContent=scanSummary(next.hasCards)
        $('#rescan').disabled=!canRescan()
      }
      return true
    }
    presentation.apply(next.preferences)
    // Keep unopened cards out of search, series and share previews.
    const fresh=next.items.filter(m=>m.fresh)
    const items=next.items.filter(m=>!m.fresh)
    const periods=new Set(items.flatMap(m=>[m.day.slice(0,4),m.day.slice(0,7)]))
    const previous=new Set(state?.fresh.map(m=>m.id))
    const arrived=state&&fresh.some(m=>!previous.has(m.id))
    state={...next,items,fresh,newReplays:next.newReplays.filter(p=>periods.has(p))}
    render()
    if(arrived)toast('A new achievement is ready to reveal')
    clearTimeout(checkTimer)
    const midnight=new Date().setHours(24,0,1,0)-Date.now()
    refreshDue=false
    checkTimer=setTimeout(()=>{
      if(document.hidden||dialog.open)refreshDue=true
      else update()
    },Math.min(midnight,next.sources.length||next.pending?30000:Infinity))
    return true
  }catch(e){toast(e.message);return false}
}
function modal(html){
  const active=document.activeElement
  const focus=active.closest('dialog')&&active.id?'#'+active.id:null
  $('#content').innerHTML=html
  if(!dialog.open)dialog.showModal()
  dialog.scrollTop=0
  const target=focus&&$(focus)
  ;(target&&!target.disabled?target:$('.close')).focus({preventScroll:true})
}
dialog.onkeydown=e=>{
  if(e.target.matches('select,input,textarea')||e.altKey||e.ctrlKey||e.metaKey)return
  const button=e.key==='ArrowRight'?$('#next'):e.key==='ArrowLeft'?$('#prev'):null
  if(button){e.preventDefault();button.click()}
}
$('.close').innerHTML=icon('close')
$('.close').onclick=()=>dialog.close()
dialog.addEventListener('close',()=>{
  if(state&&presentation.apply(state.preferences))render()
  $('#content').replaceChildren()
  document.body.append($('#toast'))
  if(refreshDue)update()
})
$('#settings').innerHTML=icon('settings',false,23)
$('#settings').onclick=()=>privacy()
for(const tab of document.querySelectorAll('nav button'))tab.onclick=()=>{
  replays=tab.id==='replays'
  future=tab.id==='future'
  render()
}
$('#find').innerHTML=icon('find')
$('#find').onclick=()=>{
  const input=$('#search')
  input.hidden=!input.hidden
  input.value=''
  input.focus()
  renderGrid()
}
$('#favorites').onclick=()=>{starred=!starred;renderGrid()}
for(const el of document.querySelectorAll('.controls select, #search'))el.oninput=renderGrid

function seriesFor(m){
  return m.series?state.items.filter(x=>x.series.toLowerCase()===m.series.toLowerCase()).reverse():[]
}
async function revealNext(event){
  const button=event.currentTarget
  const card=state.fresh.at(-1)
  if(!card||button.disabled)return
  button.disabled=true
  const saved=await update({action:'seen',id:card.id})
  button.disabled=false
  if(!saved||!button.isConnected)return
  const revealed=state.items.find(m=>m.id===card.id)
  if(!revealed)return dialog.close()
  if(tray.includes(revealed))selectMedal(revealed)
  detail(revealed,true)
}
$('#unlocks').onclick=revealNext
function render(){
  const fresh=state.fresh
  document.title=(fresh.length?'('+fresh.length+') ':'')+'Keepsake · Achievement gallery'
  const banner=$('#unlocks')
  banner.hidden=!fresh.length
  if(fresh.length){
    banner.innerHTML=`<span class="reverse" aria-hidden="true">✦</span><span>${total(fresh.length)} ready</span><strong>Reveal${fresh.length>1?' next':''} →</strong>`
  }
  $('#replays').textContent=state.newReplays.length?'Replays · '+state.newReplays.length+' new':'Replays'

  const latest=state.items[0]?.day.slice(0,4)
  const annual=$('#annual')
  annual.hidden=!latest
  annual.textContent=latest?'✦ '+latest+' Replay':''
  annual.onclick=()=>play(latest)
  if(future||replays){
    tray=[]
    selectMedal(null)
  }
  $('#grid').classList.toggle('tray',!replays&&!future)
  const layout=presentation.layout
  $('#collection').textContent=layout.tab
  $('#kicker').textContent=future?'Looking ahead':replays?'Month by month · Year by year':layout.kicker
  const current=future?'future':replays?'replays':'collection'
  for(const tab of document.querySelectorAll('nav button'))tab.setAttribute('aria-current',tab.id===current?'page':'false')
  $('#observations').hidden=future||replays||!state.history.some(x=>x.daily)
  $('#journeys').hidden=!future
  $('#grid').hidden=future
  $('h1').textContent=future?'Your journeys':replays?'Your replays':layout.title
  $('.controls').hidden=replays||future||!state.items.length
  const filter=$('#theme'), selected=filter.value
  const all=[...new Set(state.items.map(m=>m.theme))].sort()
  filter.innerHTML='<option value="">All themes</option>'+all.map(t=>`<option>${escapeText(t)}</option>`).join('')
  if(all.includes(selected))filter.value=selected
  renderGrid()
}
function renderJourneys(){
  $('#count').textContent=state.goals.length
  const section=$('#journeys')
  section.innerHTML=`<p class="muted">These possibilities can change as your plans do. Set one aside whenever you like. Your collection stays yours.</p>`+
    (state.goals.length?state.goals.map(g=>`
      <article class="goal ${g.hidden?'secret':''}">
        <span class="lock"><svg viewBox="0 0 40 40" width="40" height="40" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M13 17v-4a7 7 0 0 1 14 0v4"/><rect x="9" y="17" width="22" height="17" rx="5"/><path d="M20 23v5"/></svg></span>
        <div><span class="eyebrow">Locked</span>
        <h3>${g.hidden?'A hidden achievement':escapeText(g.title)}</h3>
        <p class="muted">${g.hidden?'The story will appear when the moment comes.':escapeText(g.condition)}</p></div>
        <button class="btn" data-goal="${g.id}">Set aside</button>
      </article>`).join(''):'<div class="empty"><h3>Room for what comes next</h3><p class="muted">Conversation reviews save observations. They leave your goals unchanged.</p></div>')
  section.onclick=e=>{
    const id=e.target.closest('[data-goal]')?.dataset.goal
    if(id&&confirm('Set this journey aside? Its locked card will be removed.'))update({action:'retire',id:+id})
  }
}
function renderGrid(){
  if(future)return renderJourneys()
  const grid=$('#grid')
  const query=$('#search').value.trim().toLowerCase()
  $('#favorites').innerHTML=icon('favorite',starred)
  $('#favorites').classList.toggle('active',starred)
  $('#favorites').setAttribute('aria-pressed',starred)
  if(replays){
    const periods=[...new Set(state.items.flatMap(m=>[m.day.slice(0,4),m.day.slice(0,7)]))]
    $('#count').textContent=periods.length
    grid.innerHTML=periods.map(p=>{
      const group=moments(p)
      return `<button class="card open recap" data-period="${p}"><div class="stack">${group.slice(0,3).map(badge).join('')}</div>
        <h3>${periodLabel(p)}</h3>${p.length===4?'<div class="eyebrow">✦ Star Atlas</div>':''}<div class="muted">${total(group.length)} · ${state.newReplays.includes(p)?'New':state.ready.includes(p)?'Ready':'So far'}</div></button>`
    }).join('')
  }else{
    tray=state.items.filter(m=>(!starred||m.favorite)&&(!$('#theme').value||m.theme===$('#theme').value)&&
      [m.title,m.story,m.theme,m.series].join(' ').toLowerCase().includes(query))
    if($('#order').selectedIndex)tray.reverse()
    $('#count').textContent=tray.length
    grid.innerHTML=tray.map(m=>`<article class="medal">
      <button class="open" data-id="${m.id}" ${presentation.layout.exhibit?'aria-pressed="false"':''}>${presentation.layout.card(m)}</button>
      <button aria-label="Favorite ${escapeText(m.title)}" aria-pressed="${!!m.favorite}" class="icon pin ${m.favorite?'on':''}" data-pin="${m.id}">${icon('favorite',m.favorite,16)}</button></article>`).join('')
    selectMedal(tray.find(m=>m.id===selectedId)||tray[0])
  }
  if(!grid.children.length&&!(state.fresh.length&&!state.items.length)){
    grid.innerHTML=state.items.length?'<div class="empty"><h3>No matching achievements</h3><p>Try a different search or filter.</p><button class="btn">Clear filters</button></div>':
      `<div class="empty"><h3>${replays?'Your first replay starts here':'Your first story is still ahead'}</h3><p class="muted">Once an achievement unlocks, you can revisit its story and play the month or year it belongs to.</p></div>`
    if(state.items.length)$('#grid .empty button').onclick=()=>{starred=false;$('#theme').value='';$('#search').value='';renderGrid()}
    else if(!replays){
      const info=state.history.length?scanSummary():state.sources.length?
        'History review is off. Choose a model and a history source in Settings.':
        'Review is off. Choose a source in Settings or explore the gallery.'
      $('#grid .empty p').textContent=info
      $('#grid .empty').insertAdjacentHTML('beforeend',`<button class="btn">${state.sources.length?'Discovery settings':'Set up Keepsake'}</button>`)
      $('#grid .empty button').onclick=()=>privacy(!state.sources.length)
    }
  }
}
function selectMedal(m){
  const exhibit=$('#exhibit')
  exhibit.hidden=!m||!presentation.layout.exhibit
  if(exhibit.hidden){exhibit.replaceChildren();return}
  selectedId=m.id
  $('.medal [aria-pressed=true][data-id]')?.setAttribute('aria-pressed',false)
  $(`[data-id="${m.id}"]`).setAttribute('aria-pressed',true)
  exhibit.innerHTML=`${badge(m)}<div class="eyebrow">${escapeText(m.theme)} · ${dateLabel(m.day)}</div>
    <h2>${escapeText(m.title)}</h2><p>${escapeText(m.story)}</p>
    <button id="read">Read in Field Journal ${icon('next',false,16)}</button>`
  $('#read').onclick=()=>detail(m)
}
$('#grid').onclick=async e=>{
  const button=e.target.closest('button')
  if(!button)return
  const {id,pin,period}=button.dataset
  if(id){
    const m=tray.find(m=>m.id===+id)
    if(!presentation.layout.exhibit)return detail(m)
    const read=selectedId===m.id||matchMedia('(max-width:760px)').matches
    selectMedal(m)
    if(read)detail(m)
  }
  if(pin&&await update({action:'favorite',id:+pin})){
    const target=$(`[data-pin="${pin}"]`)||$('#favorites')
    target.focus()
  }
  if(period)play(period)
}
function detail(m,reveal=false,pages=tray.includes(m)?tray:state.items){
  const group=seriesFor(m)
  const i=pages.indexOf(m)
  modal(`<section class="journal ${reveal?'reveal':''}">
    <div class="folio eyebrow">${reveal?badge(m):''}Field Journal ${reveal?' · Achievement unlocked':''}</div>
    <div class="spread">
      <figure class="print">${illustration(m,'print')}<figcaption>${dateLabel(m.day)}</figcaption></figure>
      <div class="entry" aria-live="polite">
        <div class="eyebrow">A page from ${m.day.slice(0,4)} · ${escapeText(m.source)}</div>
        <h2 id="title">${escapeText(m.title)}</h2>
        <p>${escapeText(m.story)}</p><span class="stamp">${escapeText(m.theme)}</span>
      </div>
    </div>
    ${group.length>1?`<button id="journey">${icon('play',true,16)}<span>${escapeText(m.series)}<small>Milestone ${group.indexOf(m)+1} of ${group.length} · Play series</small></span></button>`:''}
    ${reveal?`<div class="row pager">
      <span class="eyebrow" role="status">${state.fresh.length?state.fresh.length+' more ready':'All caught up'}</span>
      ${state.fresh.length?`<button id="next">Reveal next ${icon('next')}</button>`:'<button id="done">Done</button>'}
    </div>`:`<div class="row pager">
      <button id="prev" ${i===0?'disabled':''}>${icon('back')} Previous</button>
      <span class="eyebrow">Page ${i+1} / ${pages.length}</span>
      <button id="next" ${i===pages.length-1?'disabled':''}>Next ${icon('next')}</button>
    </div>`}
    <div class="actions"><button class="btn" id="edit">Edit</button>${state.items.length>1?'<button class="btn" id="merge">Merge</button>':''}<button class="btn primary" id="share">${icon('share',false,17)} Share card</button></div></section>`)
  if(reveal){
    if($('#next'))$('#next').onclick=revealNext
    else $('#done').onclick=()=>dialog.close()
  }else{
    $('#prev').onclick=()=>detail(pages[i-1],false,pages)
    $('#next').onclick=()=>detail(pages[i+1],false,pages)
  }
  if($('#journey'))$('#journey').onclick=()=>play(null,0,group)
  if($('#merge'))$('#merge').onclick=()=>mergeCards(m)
  $('#edit').onclick=()=>edit(m)
  $('#share').onclick=()=>share([m])
}
function mergeCards(m){
  const others=state.items.filter(x=>x.id!==m.id)
  modal(`<h2 id="title">Merge stories</h2>
    <p>Keep “${escapeText(m.title)}” and its date, artwork and theme. The other card will be removed from your collection and replays.</p>
    <form><label>Combine with<select id="other" required><option value="">Choose an achievement</option>
    ${others.map(x=>`<option value="${x.id}">${escapeText(x.title)} · ${dateLabel(x.day)}</option>`).join('')}</select></label>
    <label>Combined story<textarea rows="6" required></textarea></label>
    <small id="length"></small><div class="actions"><button type="button" id="cancel">Cancel</button>
    <button class="btn primary" id="combine" disabled>Merge cards</button></div></form>`)
  const story=$('textarea')
  const check=()=>{
    const n=Array.from(story.value.trim()).length
    $('#length').textContent=n+' / 420 characters'+(n>420?' · Shorten the story before merging.':'')
    $('#combine').disabled=!n||n>420||!$('#other').value
  }
  $('#other').onchange=()=>{
    const other=others.find(x=>x.id==$('#other').value)
    story.value=other?[...new Set([m.story,other.story])].join(' '):''
    check()
  }
  story.oninput=check
  $('#cancel').onclick=()=>detail(state.items.find(x=>x.id===m.id))
  $('form').onsubmit=async e=>{
    e.preventDefault()
    if(confirm('Merge these cards permanently?')&&await update({action:'merge',id:m.id,other:+$('#other').value,story:story.value.replace(/\s+/g,' ').trim()}))dialog.close()
  }
}
function edit(m){
  modal(`<h2 id="title">Edit achievement</h2><form>
    <label>Title<input name="title" maxlength="60" value="${escapeText(m.title)}" required></label>
    <label>Accomplishment date<input name="day" type="date" value="${m.day}" max="${state.today}" required></label>
    <label>Theme<input name="theme" maxlength="24" value="${escapeText(m.theme)}" required></label>
    <label>Series (optional)<input name="series" list="series-list" maxlength="40" value="${escapeText(m.series)}" placeholder="e.g. Finding my way outdoors"></label>
    <datalist id="series-list">${[...new Set(state.items.map(x=>x.series).filter(Boolean))].map(s=>`<option value="${escapeText(s)}"></option>`).join('')}</datalist>
    <label>Story<textarea name="story" rows="6" maxlength="420" required>${escapeText(m.story)}</textarea></label>
    <div class="actions"><button type="submit" class="btn primary">Save changes</button></div></form>
    <hr><button type="button" class="danger" id="delete">Delete</button>
    <small>Remove from your collection and replays. It may turn up again.</small>
    <button type="button" class="danger" id="suppress">Delete and don’t suggest again</button>
    <small>Keep local matching codes for this event and merged cards, without the story.</small>
    ${state.links.filter(link=>link.moment===m.id).map(link=>`<button type="button" class="danger" data-erase="${escapeText(link.session)}">Erase linked conversation data · ${escapeText(link.session.slice(0,8))}</button>`).join('')}`)
  $('form').onsubmit=async e=>{
    e.preventDefault()
    const fields=Object.fromEntries(new FormData(e.target))
    fields.story=fields.story.replace(/\s+/g,' ').trim()
    if(await update({action:'edit',id:m.id,...fields}))dialog.close()
  }
  for(const action of ['delete','suppress']){
    $('#'+action).onclick=async()=>{
      const question=action==='delete'?'Delete this achievement? It can be discovered again.':'Delete and block future matches for this achievement?'
      if(confirm(question)&&await update({action,id:m.id}))dialog.close()
    }
  }
  for(const button of dialog.querySelectorAll('[data-erase]')){
    button.onclick=async()=>{
      if(confirm('Erase this conversation’s data from Keepsake? This affects all linked cards, including pending ones. Cards supported elsewhere will keep their date but lose their wording. The original chat is unchanged.')&&
         await update({action:'erase',id:m.id,session:button.dataset.erase}))dialog.close()
    }
  }
}
$('#observations').onclick=async()=>{
  modal('<h2 id="title">Private observations</h2><div id="observed" aria-live="polite">Loading…</div>')
  const list=$('#observed')
  const items=await update({action:'observations'})
  if(!list.isConnected)return
  if(!items||!items.length){
    list.textContent=items?'No observations yet. Check scan progress in Settings.':'Could not load observations.'
    return
  }
  list.innerHTML=items.map(item=>`
    <article><hr><small>${item.reported?dateLabel(item.reported):'Undated'} · ${state.agent==='codex'?'Codex':'Hermes'}</small>
    ${item.disputed?'<p class="danger">Disputed · supporting words changed</p>':''}
    <p>${escapeText(item.summary)}</p>
    <details><summary>Supporting conversation</summary><div aria-live="polite"></div></details></article>`).join('')
  list.querySelectorAll('details').forEach((panel,i)=>{
    panel.ontoggle=async()=>{
      const body=panel.querySelector('div')
      body.replaceChildren()
      if(!panel.open)return
      body.textContent='Checking access…'
      const result=await update({action:'evidence',id:items[i].id})
      if(!panel.open||!panel.isConnected)return
      if(!result||result.error){
        body.textContent=result?.error||'Evidence unavailable.'
        return
      }
      body.innerHTML=result.turns.map(turn=>`<p><strong>${turn.role==='user'?'You':'Chat assistant'}</strong>
        <small>${turn.reported?dateLabel(turn.reported):'Undated'}</small>${escapeText(turn.text)}</p>`).join('')
    }
  })
}
function canRescan(){
  return state.history.length>0&&!state.history.some(x=>(x.mode==='full'&&!x.status.startsWith('Unavailable'))||x.verification==='Mismatch')
}
function scanSummary(hasCards=state.items.length||state.fresh.length||state.pending){
  if(!state.history.length)return 'History review is off.'
  const lines=state.history.map(x=>{
    const status=x.overdue?'Check overdue · last status: '+x.status:
      x.status==='Caught up'?'Scan complete':
      ['Checking','Reviewing','More to review'].includes(x.status)?'Scanning · '+x.status:x.status
    return [x.file,x.daily?'Daily review':'',x.mode,status,state.preferences.model,x.verification,x.tokens?x.tokens+' reported tokens':'Usage unknown'].filter(Boolean).join(' · ')
  })
  if(state.history.some(x=>x.overdue||x.status==='Waiting for plugin')){
    lines.push('Open a session with the plugin enabled in this profile. The gallery alone cannot run scans.')
  }else if(!hasCards&&state.history.every(x=>x.status==='Caught up')){
    lines.push(state.history.some(x=>x.daily)?'See Private observations in the collection. Conversation review creates no cards.':'No cards found yet.')
  }
  return lines.join('\n')
}
function privacy(setup=false){
  const labels={conversation:'Approved chats',project:'Explicit project submissions',memory:'Saved memory files'}
  const historyOptions=[
    ['codex-desktop','conversation','Codex desktop history'],
    ['codex-memory','memory','Codex saved memory'],
    ['hermes-conversation','conversation','Hermes CLI history'],
    ['hermes-memory','memory','Hermes saved memory']
  ].filter(([option])=>option.startsWith(state.agent+'-')).map(([option,source,label])=>{
    const entries=state.history.filter(x=>x.option===option)
    return `<label class="check"><input type="checkbox" data-source="${source}" value="${option}" ${entries.length?'checked':''}>
      <span>${label}</span></label>`
  }).join('')
  const prefs=state.preferences
  const savedMode=!prefs.model?'host':prefs.endpoint===state.codexEndpoint?'codex':'separate'
  const host=state.agent==='codex'?'Codex':'Hermes'
  modal(`${setup?`<div id="welcome" class="center">
      <div class="stack" aria-hidden="true">${['sprout','summit','moon'].map(motif=>badge({motif,title:motif,story:''})).join('')}</div>
      <h2 id="title">Welcome to Keepsake</h2>
      <p>Review ${host} conversations privately and revisit your collection.</p>
    </div>`:`<h2 id="title">Settings</h2>
    <button class="btn" id="setup">Open setup</button>
    <div id="appearance-options">
      <label>Interface theme<select id="interface-theme" aria-describedby="theme-hint"></select></label>
      <small id="theme-hint" aria-live="polite"></small>
      <label>Appearance<select id="appearance"><option value="system">System default</option><option value="light">Light</option><option value="dark">Dark</option></select></label>
    </div><hr>`}
    <h3>Privacy & discovery</h3>
    <small>${host} · profile ${escapeText(state.profile)}</small>
    <p>Choose sources for explicit submissions. Earlier user-only chat scans are paused after upgrade. Select history separately below to enable background review.</p>
    ${Object.entries(labels).map(([s,label])=>`<label class="check"><input type="checkbox" value="${s}" ${state.sources.includes(s)?'checked':''}><span>${s[0].toUpperCase()+s.slice(1)}<small>${label}</small></span></label>`).join('')}
    <small>The chat assistant receives no automatic judging instructions. Cards and observation summaries stay in your local profile.</small>
    <div id="preferences">
      <label>Background scan model<select id="mode"><option value="host">Off · no history review</option><option value="codex">Use Codex CLI</option><option value="separate">Use separate model</option></select></label>
      <div id="custom">
        <label>Model ID<input id="model" maxlength="120" value="${escapeText(prefs.model)}" placeholder="Model name on your server"></label>
        <small id="codex-hint">Uses your signed-in Codex CLI at low reasoning effort. Approved conversations and memory excerpts go to OpenAI. Codex usage limits apply.</small>
        <small id="server-hint">Approved conversations and memory excerpts will go to <b>${escapeText(state.availableEndpoint||'invalid endpoint')}</b>. Set KEEPSAKE_MODEL_URL to change servers.</small>
      </div>
    </div>
    <details id="history" ${state.history.length?'open':''}><summary>Review history & saved memory</summary>
    <p>The plugin reviews approved chats once, then checks for changes at 9 pm local time. A missed review runs when the plugin restarts. Opening this gallery alone does not run reviews.</p>
    <p>Both your words and the chat assistant’s visible replies may be sent again in full when a chat changes. Reviews save private observations, never cards. Chats over 12,000 visible characters stay pending. Memory files use a separate scan that can award cards. The provider may log text and charge for usage.</p>
    <p>Uncheck a source and save to stop access. Sent requests cannot be recalled. Saved observations stay local. ${state.agent==='codex'?'Codex CLI prompt history lacks replies and cannot be reviewed here.':''}</p>
    ${historyOptions}
    </details>
    ${state.agent==='hermes'?`<label class="check"><input id="remove-sources" type="checkbox" ${state.removeSources?'checked':''}><span>Remove observations and achievements when their source conversations are deleted<small>Only confirmed Hermes deletions. Keep cards with other authorized evidence.</small></span></label>`:'<small>Deleting a Codex chat keeps its cards.</small>'}
    <div class="actions" id="setup-actions">${setup?`<button class="btn" id="skip">${state.welcome?'Skip for now':'Cancel'}</button>`:''}
      <button class="btn primary" id="save">${setup?'Save & open gallery':'Save preferences'}</button></div>
    ${setup?'':`<hr>
    <h3>Scan progress</h3><small id="scan-status" role="status" style="white-space:pre-line">${escapeText(scanSummary())}</small>
    <div class="actions"><button id="rescan" class="btn" ${!canRescan()?'disabled':''}>Full retrospective rescan</button></div>
    <small>Recheck all saved history permissions, including previously reviewed entries. Existing achievements are preserved. Requires a running plugin.</small><hr>
    <div class="row"><span>${state.pending} waiting to unlock</span><button class="danger" id="clear" ${state.pending?'':'disabled'}>Clear pending</button></div>`}`)
  if(setup){
    $('#title').tabIndex=-1
    $('#title').focus({preventScroll:true})
    $('#skip').onclick=async()=>{
      if(!state.welcome||await update({action:'skipWelcome'}))dialog.close()
    }
  }else{
    $('#setup').onclick=()=>{
      if(presentation.apply(prefs))render()
      privacy(true)
    }
  }
  const displaySettings=setup?null:presentation.bindSettings(prefs,render)
  const mode=$('#mode'), model=$('#model')
  mode.value=savedMode
  function showProvider(){
    $('#custom').hidden=mode.value==='host'
    $('#codex-hint').hidden=mode.value!=='codex'
    $('#server-hint').hidden=mode.value!=='separate'
    model.placeholder=mode.value==='codex'?'e.g. gpt-6.2-sol':'Model name on your server'
  }
  mode.onchange=()=>{
    model.value=mode.value===savedMode?prefs.model:''
    $('#history').open=mode.value!=='host'
    showProvider()
    sync()
  }
  showProvider()
  const sourceBoxes=[...document.querySelectorAll('dialog input[type=checkbox]:not([data-source]):not(#remove-sources)')]
  const historyBoxes=[...document.querySelectorAll('#history input')]
  function sync(){
    for(const box of historyBoxes){
      box.disabled=mode.value==='host'||!sourceBoxes.some(s=>s.checked&&s.value===box.dataset.source)
      if(box.disabled)box.checked=false
    }
    if(setup)$('#save').disabled=state.welcome&&!sourceBoxes.some(box=>box.checked)
  }
  sourceBoxes.forEach(box=>box.onchange=sync)
  sync()
  const removeSources=$('#remove-sources')
  const rescan=$('#rescan')
  if(rescan&&state.history.length){
    const poll=setInterval(()=>{
      if(!rescan.isConnected)clearInterval(poll)
      else if(!document.hidden)update({action:'status'})
    },5000)
  }
  if(rescan)rescan.onclick=async()=>{
    if(confirm('Run a fresh review of all saved authorized history and memory? This can use significant model quota. Unsaved settings will not apply.')){
      rescan.disabled=true
      if(await update({action:'rescan'}))privacy()
      else rescan.disabled=false
    }
  }
  $('#save').onclick=async()=>{
    const name=mode.value==='host'?'':model.value.trim()
    const display=displaySettings?.()||{}
    // A visual change alone must never reauthorize a provider or resubmit permissions.
    if(displaySettings&&(display.interfaceTheme!==prefs.interfaceTheme||display.appearance!==prefs.appearance)&&
       name===prefs.model&&mode.value===savedMode&&(!removeSources||removeSources.checked===state.removeSources)&&
       [...sourceBoxes,...historyBoxes].every(box=>box.checked===box.defaultChecked)){
      if(await update({action:'display',...display})){dialog.close();toast('Preferences saved')}
      return
    }
    const endpoint=mode.value==='codex'?state.codexEndpoint:state.availableEndpoint
    if(mode.value!=='host'&&(!name||!endpoint)){
      toast('Enter a model ID and check the endpoint.')
      return
    }
    const sources=sourceBoxes.filter(x=>x.checked).map(x=>x.value)
    const history=historyBoxes.filter(x=>x.checked).map(x=>x.value)
    const daily=history.some(id=>id==='codex-desktop'||id==='hermes-conversation')
    const permission=daily?'Review both speakers in full at setup and in changed conversations each day. ':''
    if(history.length&&!confirm(permission+'Allow scans of '+history.join(', ')+' with '+name+' at '+(mode.value==='codex'?'OpenAI via Codex CLI':endpoint)+'? Text may be logged and usage charges may apply.'))return
    if(await update({action:'sources',sources,history,dailyReview:daily,background:!!history.length,removeSources:!!removeSources?.checked,...display,model:name,endpoint})){
      dialog.close()
      toast(history.length?'Saved · Check scan progress in Settings':'Saved · Background review off')
    }
  }
  if(!setup)$('#clear').onclick=async()=>{
    if(confirm('Delete all pending achievements?')&&await update({action:'clear'}))privacy()
  }
}
function recapSummary(group){
  const first=new Map()
  for(const item of group){
    if(!item.series)continue
    const key=item.series.toLowerCase()
    if(!first.has(key))first.set(key,item)
  }
  for(const item of [...group].reverse()){
    const start=first.get(item.series.toLowerCase())
    if(start&&start!==item)return start.series+' · From “'+start.title+'” to “'+item.title+'”'
  }
  return [...new Set(group.map(x=>x.theme))].join(' · ')
}
// Use a fixed-size window so the constellation never crowds its labels.
const starHeights=[40,70,24,54,18,65]
function constellation(group,start){
  const page=group.slice(start,start+starHeights.length)
  const points=page.map((_,i)=>[50+(i-(page.length-1)/2)*15,starHeights[i]])
  return `<div class="sky"><div class="map"><svg aria-hidden="true" viewBox="0 0 800 320" preserveAspectRatio="none">
    ${repeat(100,i=>`<circle cx="${i*83%797}" cy="${i*i*17%317}" r="${.4+i%4*.32}" fill="#e4d9ff" opacity="${.25+i%5*.12}"/>`)}
    <g stroke="#c6c4ff44" fill="none">
      <ellipse cx="400" cy="156" rx="373" ry="116" transform="rotate(-8 400 156)"/>
      <ellipse cx="400" cy="156" rx="290" ry="113" transform="rotate(14 400 156)"/>
      <polyline points="${points.map(([x,y])=>x*8+','+y*3.2).join(' ')}" stroke="#dfd2a7ac" stroke-width="1.5" stroke-dasharray="5 5"/>
    </g></svg>
    ${page.map((m,i)=>`<button style="left:${points[i][0]}%;top:${points[i][1]}%" data-star="${start+i}" aria-pressed="false" aria-label="${escapeText(m.title)} · ${dateLabel(m.day)}">
      <i aria-hidden="true">✦</i><span>${escapeText(m.title)}</span></button>`).join('')}
  </div></div>`
}

function starAtlas(year,group){
  const n=group.length
  modal(`<section class="atlas">
    <div class="folio"><span class="eyebrow">Star Atlas · ${year}</span>
      <select id="index" aria-label="Jump to a story">${group.map((item,j)=>`<option value="${j}">${j+1}. ${dateLabel(item.day)} · ${escapeText(item.title)}</option>`).join('')}
      <option value="${n}">Year in review</option></select></div>
    <div id="chart"></div>
    <div class="legend" aria-live="polite"></div>
    <div class="row pager">
      <button id="prev">${icon('back')} Previous</button>
      <button id="share">${icon('share',false,17)} Share recap</button>
      <button id="next"></button>
    </div></section>`)
  const index=$('#index')
  let chartStart
  function show(i){
    const m=group[i]
    const focused=document.activeElement.matches('[data-star]')
    index.value=i
    const start=Math.floor(Math.min(i,n-1)/starHeights.length)*starHeights.length
    if(chartStart!==start){
      $('#chart').innerHTML=constellation(group,start)
      chartStart=start
    }
    for(const star of document.querySelectorAll('[data-star]'))star.setAttribute('aria-pressed',+star.dataset.star===i)
    $('.legend').innerHTML=`${m?badge(m):''}<div>
      <div class="eyebrow">${m?`${i+1} / ${n} · ${escapeText(m.theme)} · ${dateLabel(m.day)}`:'Year in review'}</div>
      <h2 id="title">${m?escapeText(m.title):total(n)}</h2>
      <p>${escapeText(m?m.story:recapSummary(group))}</p></div>`
    if(!i&&document.activeElement===$('#prev'))$('#next').focus()
    $('#prev').disabled=i===0
    $('#next').innerHTML=`${m?i===n-1?'Finish':'Next':'Replay'} ${icon('next')}`
    if(focused)($(`[data-star="${i}"]`)||$('#next')).focus()
  }
  index.onchange=()=>show(+index.value)
  $('#chart').onclick=e=>{
    const star=e.target.closest('[data-star]')
    if(star)show(+star.dataset.star)
  }
  $('#prev').onclick=()=>show(+index.value-1)
  $('#next').onclick=()=>show((+index.value+1)%(n+1))
  $('#share').onclick=()=>share(group,year)
  show(0)
}

function play(period,i=0,group=moments(period)){
  if(i===0&&state.newReplays.includes(period))update({action:'seen',period})
  if(period?.length===4)return starAtlas(period,group)
  const m=group[i], n=group.length
  const label=period?periodLabel(period):group[0].series
  modal(`<div class="eyebrow">${escapeText(label)} ${period?'Replay':'· Series'}</div>
    <div class="progress">${repeat(n,j=>`<i class="${j<=i?'done':''}"></i>`)}</div>
    <div class="center">${m?badge(m):group.slice(0,3).map(badge).join('')}
    <h2 id="title">${m?escapeText(m.title):total(n)}</h2>
    <div class="muted">${m?dateLabel(m.day):escapeText(label)}</div>
    <p>${m?escapeText(m.story):escapeText(recapSummary(group))}</p></div>
    <div class="row"><button class="btn" id="prev" aria-label="Previous" ${i?'':'disabled'}>${icon('back')}</button>
    <button id="share">${icon('share',false,17)} Share recap</button>
    <button class="btn primary" id="next">${m?i===n-1?'Finish':'Next':'Replay'}</button></div>`)
  $('#prev').onclick=()=>play(period,i-1,group)
  $('#next').onclick=()=>play(period,(i+1)%(n+1),group)
  $('#share').onclick=()=>share(group,period?label:"My Journey")
}

function share(group,period){
  modal(`<h2 id="title">Share ${period?'recap':'card'}</h2>
    <small>Only the image below will be shared. Check the titles before sharing.</small>
    ${period?`<details><summary>Choose achievements</summary>${group.map((m,i)=>`<label class="check"><input class="include" type="checkbox" value="${i}" checked>${escapeText(m.title)}</label>`).join('')}</details>`:''}
    <label class="check"><input type="checkbox" id="stories"> Include story text</label>
    <div style="max-height:48vh;overflow:auto"><canvas id="preview"></canvas></div><p id="warning"></p>
    <div class="actions"><button class="btn primary" id="download" disabled>Save PNG</button><button class="btn" id="send" hidden>Share…</button></div>`)
  const canvas=$('#preview'), save=$('#download'), send=$('#send')
  let revision=0
  async function draw(){
    const current=++revision
    save.disabled=true
    send.hidden=true
    $('#warning').textContent=''
    canvas.hidden=true
    const list=period?Array.from(document.querySelectorAll('.include:checked'),el=>group[el.value]):group
    if(!list.length){$('#warning').textContent='Choose at least one achievement.';return}
    const show=$('#stories').checked
    const ctx=canvas.getContext('2d')
    function lines(text,font,width){
      ctx.font=font
      const out=[]
      let line=''
      for(const part of text.split(/(\s+)/)){
        if(ctx.measureText(line+part).width>width&&line.trim()){out.push(line.trim());line=''}
        for(const c of part){
          if(ctx.measureText(line+c).width>width){out.push(line);line=''}
          line+=c
        }
      }
      if(line.trim())out.push(line.trim())
      return out
    }
    const head=period?'bold 42px Georgia':'bold 62px Georgia', body='34px sans-serif'
    const rows=list.map(m=>{
      const title=lines(m.title,head,period?700:940)
      const story=show?lines(m.story,body,period?700:940):[]
      const height=(period?52:76)*title.length+story.length*46
      return {m,title,story,size:period?Math.max(288,height+100):height+720}
    })
    const height=rows.reduce((v,r)=>v+r.size,period?290:220)
    if(height>15000){$('#warning').textContent='Select fewer achievements to fit one image.';return}
    try{
      const images=await Promise.all(rows.map(async r=>{
        const img=new Image()
        img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(illustration(r.m))
        await img.decode()
        return img
      }))
      if(current!==revision||!canvas.isConnected)return
      canvas.width=1080
      canvas.height=height
      ctx.fillStyle='#f8f5ec'
      ctx.fillRect(0,0,1080,height)
      ctx.strokeStyle='#bfbda8'
      ctx.lineWidth=3
      ctx.strokeRect(24,24,1032,height-48)
      ctx.fillStyle='#263762'
      ctx.textAlign='center'
      ctx.font='bold 38px Georgia'
      ctx.fillText('✦  Keepsake',540,104)
      if(period){ctx.font='64px Georgia';ctx.fillText(period+' Replay',540,193)}
      let y=period?230:144
      rows.forEach(({title,story,size},i)=>{
        const x=period?310:540
        ctx.drawImage(images[i],period?64:250,period?y+size/2-106:y,period?212:580,period?212:580)
        ctx.textAlign=period?'left':'center'
        let line=y+(period?(size-title.length*52-story.length*46)/2+38:670)
        ctx.font=head
        ctx.fillStyle='#1c2850'
        title.forEach(t=>{ctx.fillText(t,x,line);line+=period?52:76})
        ctx.fillStyle='#4a5268'
        ctx.font=body
        story.forEach(t=>{ctx.fillText(t,x,line+8);line+=46})
        y+=size
      })
      canvas.hidden=false
      const blob=await new Promise(resolve=>canvas.toBlob(resolve))
      if(!blob||revision!==current)return
      const file=new File([blob],'keepsake.png',{type:'image/png'})
      save.disabled=false
      save.onclick=()=>{
        const a=document.createElement('a')
        a.href=URL.createObjectURL(file)
        a.download=file.name
        a.click()
        setTimeout(()=>URL.revokeObjectURL(a.href),30000)
      }
      if(navigator.canShare?.({files:[file]})){
        send.hidden=false
        send.onclick=async()=>{
          try{await navigator.share({files:[file]})}
          catch(e){if(e.name!=='AbortError')toast('Sharing unavailable. Save the PNG instead.')}
        }
      }
    }catch(e){console.error(e);toast('Could not create this image. Try fewer achievements.')}
  }
  for(const input of document.querySelectorAll('dialog input'))input.onchange=draw
  draw()
}
update().then(ok=>{if(ok&&state.welcome)privacy(true)})
document.addEventListener('visibilitychange',()=>{if(refreshDue&&!dialog.open&&!document.hidden)update()})
window.addEventListener('focus',()=>{if(!dialog.open&&state)update()})
