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
let state, replays=false, future=false, starred=false, timer, checkTimer, refreshDue=false
const dateLabel=day=>new Date(day+'T12:00:00').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})
const periodLabel=p=>p.length===4?p:new Date(p+'-01T12:00:00').toLocaleDateString('en-US',{month:'long',year:'numeric'})
const moments=p=>state.items.filter(m=>m.day.startsWith(p)).reverse()
const total=n=>n+' achievement'+(n===1?'':'s')
const badge=m=>`<span class="patch">${patch(m)}</span>`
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
    document.documentElement.dataset.appearance=next.preferences.appearance
    // Keep unopened cards out of search, series and share previews.
    const fresh=next.items.filter(m=>m.fresh)
    const items=next.items.filter(m=>!m.fresh)
    const periods=new Set(items.flatMap(m=>[m.day.slice(0,4),m.day.slice(0,7)]))
    state={...next,items,fresh,newReplays:next.newReplays.filter(p=>periods.has(p))}
    render()
    clearTimeout(checkTimer)
    const midnight=new Date().setHours(24,0,1,0)-Date.now()
    refreshDue=false
    checkTimer=setTimeout(()=>{
      if(document.hidden||dialog.open)refreshDue=true
      else update()
    },Math.min(midnight,next.pending?300000:Infinity))
    return true
  }catch(e){toast(e.message);return false}
}
function modal(html){
  $('#content').innerHTML=html
  if(!dialog.open)dialog.showModal()
  dialog.scrollTop=0
  $('.close').focus()
}
$('.close').innerHTML=icon('close')
$('.close').onclick=()=>dialog.close()
dialog.addEventListener('close',()=>{
  if(state)document.documentElement.dataset.appearance=state.preferences.appearance
  $('#content').replaceChildren()
  document.body.append($('#toast'))
  if(refreshDue)update()
})
$('#settings').innerHTML=icon('settings',false,23)
$('#settings').onclick=privacy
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
function render(){
  const fresh=state.fresh
  const banner=$('#unlocks')
  banner.hidden=!fresh.length
  if(fresh.length){
    banner.innerHTML=`<span>✦ &nbsp; ${total(fresh.length)} unlocked</span><strong>Reveal ${fresh.length>1?'next':''} →</strong>`
    banner.onclick=async()=>{
      banner.disabled=true
      const id=fresh.at(-1).id
      if(await update({action:'seen',id})){
        const card=state.items.find(m=>m.id===id)
        if(card)detail(card,true)
      }
      banner.disabled=false
    }
  }
  $('#replays').textContent=state.newReplays.length?'Replays · '+state.newReplays.length+' new':'Replays'

  const waiting=fresh.length&&!state.items.length
  const latest=state.items[0]?.day.slice(0,4)||state.today.slice(0,4)
  const year=moments(latest)
  const themes=new Set(year.map(m=>m.theme))
  $('#hero').innerHTML=landscape()+`<div class="eyebrow">${year.length?'Year in review':'Welcome to Keepsake'}</div>
    <h2>${year.length?'Your '+latest+' Replay':waiting?'A moment to remember':'A life in little moments'}</h2>
    <p>${year.length?total(year.length)+' across '+themes.size+' theme'+(themes.size===1?'':'s'):waiting?'Your first surprise is ready below.':state.sources.length?'Discovery is on. New achievements will appear here.':'Choose what your agent can notice.'}</p>
    <button>${year.length?icon('play',true,15)+' Play replay':'Discovery settings'}</button>`
  $('#hero button').onclick=()=>year.length?play(latest):privacy()
  $('#hero').hidden=future
  $('#collection').classList.toggle('active',!replays&&!future)
  $('#future').classList.toggle('active',future)
  $('#journeys').hidden=!future
  $('#grid').hidden=future
  $('#replays').classList.toggle('active',replays)
  $('h1').textContent=future?'Your journeys':replays?'Your replays':'Your collection'
  $('.controls').hidden=replays||future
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
      </article>`).join(''):'<div class="empty"><h3>Room for what comes next</h3><p class="muted">Your agent can notice a goal when you talk about something you hope to do.</p></div>')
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
      return `<button class="card open recap" data-period="${p}"><div>${group.slice(0,3).map(badge).join('')}</div>
        <h3>${periodLabel(p)}</h3><div class="muted">${total(group.length)} · ${state.newReplays.includes(p)?'New':state.ready.includes(p)?'Ready':'So far'}</div></button>`
    }).join('')
  }else{
    const list=state.items.filter(m=>(!starred||m.favorite)&&(!$('#theme').value||m.theme===$('#theme').value)&&
      [m.title,m.story,m.theme,m.series].join(' ').toLowerCase().includes(query))
    if($('#order').selectedIndex)list.reverse()
    $('#count').textContent=list.length
    grid.innerHTML=list.map(m=>`<article class="card">
      <button class="open" data-id="${m.id}">${badge(m)}<h3>${escapeText(m.title)}</h3>
      <span class="meta"><span>${escapeText(m.theme)}</span><i></i><span>${dateLabel(m.day)}</span></span></button>
      <button aria-label="Favorite ${escapeText(m.title)}" aria-pressed="${!!m.favorite}" class="icon pin ${m.favorite?'on':''}" data-pin="${m.id}">${icon('favorite',m.favorite)}</button></article>`).join('')
  }
  if(!grid.children.length&&!(state.fresh.length&&!state.items.length)){
    grid.innerHTML=state.items.length?'<div class="empty"><h3>No matching achievements</h3><p>Try a different search or filter.</p><button class="btn">Clear filters</button></div>':
      `<div class="empty"><h3>${replays?'Your first replay starts here':'Your first story is still ahead'}</h3><p class="muted">Once an achievement unlocks, you can revisit its story and play the month or year it belongs to.</p></div>`
    if($('.empty button'))$('.empty button').onclick=()=>{starred=false;$('#theme').value='';$('#search').value='';renderGrid()}
  }
}
$('#grid').onclick=e=>{
  const button=e.target.closest('button')
  if(!button)return
  const {id,pin,period}=button.dataset
  if(id)detail(state.items.find(m=>m.id==id))
  if(pin)update({action:'favorite',id:+pin})
  if(period)play(period)
}
function detail(m,reveal=false){
  const group=seriesFor(m)
  modal(`<div class="center ${reveal?'reveal':''}">
    ${reveal?'<div class="eyebrow">✦ &nbsp; Achievement unlocked &nbsp; ✦</div>':''}
    ${badge(m)}<div class="eyebrow">${escapeText(m.theme)}</div>
    <h2 id="title">${escapeText(m.title)}</h2><div class="muted">${dateLabel(m.day)} · From ${m.source}</div>
    <p>${escapeText(m.story)}</p></div>
    ${group.length>1?`<button id="journey">${icon('play',true,16)}<span>${escapeText(m.series)}<small>Milestone ${group.indexOf(m)+1} of ${group.length} · Play series</small></span></button>`:''}
    <div class="actions"><button class="btn" id="edit">Edit</button>${state.items.length>1?'<button class="btn" id="merge">Merge</button>':''}<button class="btn primary" id="share">${icon('share',false,17)} Share card</button></div>`)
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
    <div class="row"><button type="button" class="danger" id="delete">Delete</button><button class="btn primary">Save changes</button></div></form>`)
  $('form').onsubmit=async e=>{
    e.preventDefault()
    const fields=Object.fromEntries(new FormData(e.target))
    fields.story=fields.story.replace(/\s+/g,' ').trim()
    if(await update({action:'edit',id:m.id,...fields}))dialog.close()
  }
  $('#delete').onclick=async()=>{
    if(confirm('Permanently delete this achievement from your collection and replays?')&&await update({action:'delete',id:m.id}))dialog.close()
  }
}
function privacy(){
  const labels={conversation:'What you share directly in conversation',project:'Your milestones in projects the agent is working on',memory:'Experiences already recalled by the agent'}
  const historyOptions=['codex','hermes'].flatMap(agent=>['conversation','memory'].map(source=>{
    const entries=state.history.filter(x=>x.agent===agent&&x.source===source)
    const status=entries.map(x=>x.file+' · '+x.status).join(' / ')
    return `<label class="check"><input type="checkbox" data-source="${source}" value="${agent}-${source}" ${entries.length?'checked':''}>
      <span>${agent==='codex'?'Codex':'Hermes'} ${source==='conversation'?'CLI history':'saved memory'}<small>${escapeText(status)}</small></span></label>`
  })).join('')
  const prefs=state.preferences
  modal(`<h2 id="title">Settings</h2>
    <div id="preferences">
      <label>Appearance<select id="appearance"><option value="system">System default</option><option value="light">Light</option><option value="dark">Dark</option></select></label>
      <label>Discovery model<select id="mode"><option value="host">Use host agent</option><option value="separate">Use separate model</option></select></label>
      <div id="custom">
        <label>Model ID<input id="model" maxlength="120" value="${escapeText(prefs.model)}" placeholder="Model name on your server"></label>
        <small>Selected excerpts, active goal conditions and authorized history batches will go to <b>${escapeText(state.availableEndpoint||'invalid endpoint')}</b>. Set KEEPSAKE_MODEL_URL to change servers.</small>
      </div>
    </div><hr><h3>Privacy & discovery</h3><p>Choose which sources your agents may use. Turn them all off to pause discovery.</p>
    ${Object.entries(labels).map(([s,label])=>`<label class="check"><input type="checkbox" value="${s}" ${state.sources.includes(s)?'checked':''}><span>${s[0].toUpperCase()+s.slice(1)}<small>${label}</small></span></label>`).join('')}
    <small>The discovery model receives active goal conditions, including hidden ones. Enabled sources can create journeys.</small>
    <details id="history" ${state.history.length?'open':''}><summary>Review history & saved memory</summary>
    <p>Choose sources above first. Selected excerpts go to your discovery model and may be logged by its provider. In host mode, they enter your eligible local chats. Use only in private chats.</p>
    ${historyOptions}
    <small>Up to 8 records per turn. After catching up, check daily for changes. Uncheck to stop future reviews.</small></details>
    <p class="muted">Stories are local. Your agent and its provider can see tool inputs.</p>
    <button class="btn primary" id="save">Save preferences</button><hr>
    <div class="row"><span>${state.pending} waiting to unlock</span><button class="danger" id="clear" ${state.pending?'':'disabled'}>Clear pending</button></div>`)
  const appearance=$('#appearance'), mode=$('#mode'), model=$('#model')
  appearance.value=prefs.appearance
  appearance.onchange=()=>document.documentElement.dataset.appearance=appearance.value
  mode.value=prefs.model?'separate':'host'
  mode.onchange=()=>$('#custom').hidden=mode.value==='host'
  mode.onchange()
  const sourceBoxes=[...document.querySelectorAll('dialog input[type=checkbox]:not([data-source])')]
  const historyBoxes=[...document.querySelectorAll('#history input')]
  function sync(){
    for(const box of historyBoxes){
      box.disabled=!sourceBoxes.some(s=>s.checked&&s.value===box.dataset.source)
      if(box.disabled)box.checked=false
    }
  }
  sourceBoxes.forEach(box=>box.onchange=sync)
  sync()
  $('#save').onclick=async()=>{
    const name=mode.value==='host'?'':model.value.trim()
    if(mode.value==='separate'&&(!name||!state.availableEndpoint)){
      toast('Enter a model ID and check the endpoint.')
      return
    }
    if(name&&(name!==prefs.model||prefs.endpoint!==state.availableEndpoint)&&
      !confirm('Allow Keepsake to send enabled evidence, goal conditions and any authorized history to '+state.availableEndpoint+' for discovery?'))return
    const sources=sourceBoxes.filter(x=>x.checked).map(x=>x.value)
    const history=historyBoxes.filter(x=>x.checked).map(x=>x.value)
    if(await update({action:'sources',sources,history:history.sort(),appearance:appearance.value,model:name,endpoint:state.availableEndpoint})){dialog.close();toast('Preferences saved')}
  }
  $('#clear').onclick=async()=>{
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
function play(period,i=0,group=moments(period)){
  if(i===0&&state.newReplays.includes(period))update({action:'seen',period})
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
        img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(patch(r.m))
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
update()
document.addEventListener('visibilitychange',()=>{if(refreshDue&&!dialog.open&&!document.hidden)update()})
window.addEventListener('focus',()=>{if(!dialog.open&&state)update()})
