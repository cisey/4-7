import {STORAGE_KEY,MAX_BACKUP,dateKey,weekOf,weekDates,addDays,fresh,decode,encode,addHabit,editHabit,toggleDay,
        archiveHabit,setWeekPaused,pausedAt,changeWeekStart,weekProgress,successfulWeeks,targetAt,targetPlan,widgetProjection,widgetRolloverPlan,applyWidgetMarks,periodOf,stepPeriod,earliestHistoryPeriod,monthHistory,annualHistory} from './model.mjs';

const $ = id => document.getElementById(id);
const format = (key, options) => new Intl.DateTimeFormat('tr-TR',{...options,timeZone:'UTC'}).format(new Date(key+'T00:00:00Z'));
const themeKey = 'cisey.4-7.theme';
const backupKey='cisey.4-7.lastBackup.v1';
const native = globalThis.FourSevenNative || null;
let nativeImporting=false, nativeChunks=[], nativeLength=0;
let lastWidgetSnapshot=null;
let state = fresh(), raw = null, invalid = false, storageAvailable = true, editId = null, returnFocus = null;
let today = dateKey(), view = weekOf(today,1), busy = false;
let historyMode='week', historyAnchor=null;
let editorPlan = null, pickerRevision = null, pauseStart=null;
function showError(message) { $('error').textContent = message; $('error').hidden = !message; }
function notice(message) { $('notice').textContent = message; $('notice').hidden = !message; }
function editorError(message) { $('editor-error').textContent=message; $('editor-error').hidden=!message; }
function readRaw() { return localStorage.getItem(STORAGE_KEY); }
function readState() {
  try {
    raw = readRaw();
    storageAvailable = true;
    state = raw === null ? fresh() : decode(raw);
    invalid = false; showError('');
  } catch(err) {
    // Do not overwrite damaged storage; an explicit restore or raw export is available.
    invalid = true;
    try { raw = readRaw(); } catch { storageAvailable = false; }
    showError(storageAvailable ? 'Kayıtlar okunamadı. Mevcut dosya korunuyor. Yedeği indir veya doğrulanmış bir yedekten yükle.' : 'Tarayıcı depolamasına erişilemiyor. Değişiklik yapılmadı.');
  }
}
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const dark = theme === 'dark';
  $('theme').textContent = dark ? 'Açık' : 'Koyu';
  $('theme').setAttribute('aria-label',dark?'Açık temaya geç':'Koyu temaya geç');
  $('theme').setAttribute('aria-pressed',String(dark));
  document.querySelector('meta[name=theme-color]').content = dark?'#141b19':'#f5f5f1';
  native?.themeChanged(dark);
}
function initializeTheme() {
  let theme; try { theme=localStorage.getItem(themeKey); } catch {}
  setTheme(theme==='dark'||theme==='light'?theme:(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'));
}
$('theme').addEventListener('click',() => {
  const theme = document.documentElement.dataset.theme==='dark'?'light':'dark';
  setTheme(theme);
  try { localStorage.setItem(themeKey,theme); } catch { notice('Tema tercihi bu oturumda kullanılabilir; kaydedilemedi.'); }
  publishWidget();
});

function node(tag,className,text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}
function earliestStart() {
  const dates = state.habits.map(h => h.targets[0].from).sort();
  return weekOf(dates[0] && dates[0]<today ? dates[0] : today,state.weekStart);
}
function currentWeek() { return weekOf(today,state.weekStart); }
// Keep Android navigation bounded only by safely representable calendar dates.
function calendarBounds(mode){
  return mode==='week'?[weekOf('1900-01-01',state.weekStart),weekOf('9998-12-31',state.weekStart)]:
    [periodOf('1900-01-01',mode),periodOf('9998-12-31',mode)];
}
function periodBounds(mode){return calendarBounds(mode);}
function normalizeView() {
  const [first,last]=periodBounds('week');
  if (view>last) view=last;
  if (view<first) view=first;
  view=weekOf(view,state.weekStart);
}
function refreshBackupLabel(){
  const el=$('last-backup');el.hidden=false;
  let date;try{date=new Date(localStorage.getItem(backupKey)||'');}catch{}
  el.textContent=(native?'Son yedek: ':'Son yedek indirme isteği: ')+(date&&Number.isFinite(date.getTime())?new Intl.DateTimeFormat('tr-TR',{dateStyle:'short',timeStyle:'short'}).format(date):native?'Henüz alınmadı':'Henüz istek yok');
}
function render() {
  refreshBackupLabel();
  if(historyMode!=='week'){renderHistory();publishWidget();return;}
  updateHistorySelector();
  $('add').hidden=false;$('week-range').hidden=false;
  normalizeView();
  const last=addDays(view,6), current=view===currentWeek(), future=view>currentWeek();
  const [firstBound,lastBound]=periodBounds('week');
  $('week-title').textContent=current?'Bu hafta':future?'Gelecek hafta':'Geçmiş hafta';
  $('week-range').textContent=view.slice(0,4)===last.slice(0,4)?
    format(view,{day:'numeric',month:'long'})+' – '+format(last,{day:'numeric',month:'long',year:'numeric'}):
    format(view,{day:'numeric',month:'short',year:'numeric'})+' – '+format(last,{day:'numeric',month:'short',year:'numeric'});
  $('previous').disabled=view<=firstBound||invalid;
  $('next').disabled=view>=lastBound||invalid;
  $('previous').setAttribute('aria-label','Önceki hafta');$('next').setAttribute('aria-label','Sonraki hafta');
  $('previous').title=$('previous').disabled?'Takvim başlangıcı':'Önceki hafta';
  $('next').title=$('next').disabled?'Takvim sonu':'Sonraki hafta';
  
  $('today').textContent='Bugün';
  $('today').hidden=current;
  $('add').hidden=!current;$('add').disabled=invalid||busy;
  $('week-start').value=String(state.weekStart); $('week-start').disabled=invalid||busy;
  $('export').disabled=(!storageAvailable || (invalid && raw===null));
  $('import').disabled=!storageAvailable||busy||nativeImporting;
  const active=state.habits.filter(h=>!h.archived && h.targets[0].from<=last && (!future&&(h.created<=today||h.days.some(d=>d>=view&&d<=last&&d<=today))));
  const paused=active.filter(h=>pausedAt(h,view)).length;
  const completed=active.filter(h=>weekProgress(h,view,today).achieved).length;
  $('summary').textContent=invalid?'Kayıtlar korunuyor.':active.length?completed+' / '+(active.length-paused)+' hedef tamamlandı'+(paused?' · '+paused+' duraklatıldı':''):!current?'Bu dönemde kayıt yok':'Henüz alışkanlık yok';
  const container=$('habits');
  container.replaceChildren();
  container.setAttribute('aria-label','Haftalık alışkanlıklar');
  container.classList.toggle('weekly-matrix',!!native);
  if(native && !invalid && active.length){
    const shared=node('div','matrix-dates');shared.setAttribute('aria-label','Haftanın günleri');
    for(const day of weekDates(view)){
      const cell=node('span','matrix-date'+(day===today?' current-day':''));
      cell.append(node('span','',format(day,{weekday:'short'}).replace('.','').slice(0,3)),node('strong','',String(Number(day.slice(-2)))));
      shared.append(cell);
    }
    container.append(shared);
  }
  if (invalid) {
    const empty=node('div','empty'); empty.append(node('h3','','Kayıtları kurtar'),node('p','','Ayarlar ve yedek bölümünden yedeğini alabilirsin.')); container.append(empty);
  } else if (!active.length) {
    const empty=node('div','empty');
    empty.append(node('h3','',current?'İlk alışkanlığını ekle':future?'Bu hafta henüz gelmedi':'Bu hafta kayıt yok'),
      node('p','',current?'Örneğin: haftada dört gün Arapça çalış.':future?'Bugüne dönebilir veya takvimde gezinebilirsin.':'Diğer haftalara bakabilirsin.'));
    container.append(empty);
  }
  if (!invalid) for (const h of active) {
    const card=node('article','habit'+(native?' matrix-card':'')); card.dataset.id=h.id;
    const heading=node('div','habit-heading'), names=node('div');
    names.append(node('h3','',h.name));
    if(h.note) names.append(node('p','',h.note));
    const edit=node('button','habit-edit','Düzenle'); edit.type='button';
    edit.dataset.edit=h.id; edit.setAttribute('aria-label',h.name+' alışkanlığını düzenle');
    edit.disabled=busy; edit.addEventListener('click',()=>openEditor(h.id,edit));
    if(native){edit.textContent='';edit.append(node('span','matrix-name',h.name),node('span','matrix-edit-mark','›'));heading.append(edit);}
    else heading.append(names,edit);
    const prog=weekProgress(h,view,today), stat=node('div','status-line');
    const fullStatus=prog.paused?'Ⅱ Duraklatıldı':prog.achieved?'✓ Hedef tamamlandı':prog.remaining+' gün kaldı';
    const count=node('span','count',prog.count+'/'+prog.target);
    const status=node('span','status'+(prog.achieved?' achieved':''),native?(prog.paused?'Ⅱ Duraklatıldı':prog.achieved?'✓':''):fullStatus);
    if(native){count.setAttribute('aria-label',prog.count+'/'+prog.target+' · '+fullStatus);status.title=fullStatus;status.hidden=!prog.paused&&!prog.achieved;}
    stat.append(count,status);
    if(native)heading.append(stat);
    const days=node('div','day-grid');
    for (const day of weekDates(view)) {
      const done=h.days.includes(day)&&day<=today;
      const btn=node('button','day'+(day===today?' today':'')); btn.type='button';
      btn.dataset.day=day; btn.dataset.habit=h.id;
      btn.setAttribute('aria-pressed',String(done)); btn.setAttribute('aria-label',h.name+' · '+format(day,{weekday:'long',day:'numeric',month:'long',year:'numeric'})+(done?' · tamamlandı':' · işaretlenmedi'));
      if(day===today)btn.setAttribute('aria-current','date');
      // The first target is effective for its entire starting week. This permits
      // entering a forgotten mark earlier in that week, even before app setup.
      const notStarted=day<h.targets[0].from, futureDay=day>today;
      btn.disabled=notStarted || futureDay || busy;
      btn.setAttribute('aria-label',h.name+' · '+format(day,{weekday:'long',day:'numeric',month:'long',year:'numeric'})+(done?' · tamamlandı':futureDay?' · henüz gelmedi':notStarted?' · takip öncesi':' · işaretlenmedi'));
      if(native){
        btn.classList.toggle('matrix-untracked',notStarted&&!done);
        btn.classList.toggle('matrix-future',futureDay);
        btn.setAttribute('aria-label',h.name+' · '+format(day,{weekday:'long',day:'numeric',month:'long',year:'numeric'})+(done?' · tamamlandı':futureDay?' · henüz gelmedi':notStarted?' · takip öncesi':' · işaretlenmedi'));
        btn.append(node('span','symbol',done?'✓':futureDay||notStarted?'–':day===today?'●':'·'));
      }else btn.append(node('span','weekday',format(day,{weekday:'short'}).replace('.','').slice(0,3)),
        node('span','date',String(Number(day.slice(-2)))),node('span','symbol',done?'✓':futureDay||notStarted?'–':day===today?'●':'·'));
      btn.addEventListener('click',async()=>{
        refreshDate();
        if(await commit(s=>toggleDay(s,h.id,day,today))) {
          const updated=container.querySelector('[data-habit="'+h.id+'"][data-day="'+day+'"]');
          updated?.focus({preventScroll:true});
        }
      });
      days.append(btn);
    }
    const bottom=node('div','habit-footer');
    const success=successfulWeeks(h,state.weekStart,today);
    bottom.append(node('span','',success+' başarılı hafta'));
    const plan=targetPlan(h,today,state.weekStart);
    const nextWeek=addDays(currentWeek(),7), nextTarget=targetAt(h,nextWeek);
    // A reached target can still first affect a future grouped week. Show it
    // without offering that historical record for editing.
    if (nextTarget!==plan.current && plan.effective!==nextWeek)
      bottom.append(node('span','', 'Gelecek hafta: '+nextTarget+'/7'));
    if (plan.pending || nextTarget!==plan.current && plan.effective===nextWeek) {
      const label=plan.effective===nextWeek?'Gelecek hafta':format(plan.effective,{day:'numeric',month:'short',year:'numeric'});
      bottom.append(node('span','',label+': '+targetAt(h,plan.effective)+'/7'));
    }
    // The count remains authoritative; the thin track is redundant visually.
    const progress=node('div','habit-progress'), fill=node('span','habit-progress-fill');
    progress.setAttribute('aria-hidden','true');
    progress.hidden=!!prog.paused;
    fill.style.width=Math.min(100,prog.count/prog.target*100)+'%';
    progress.append(fill);
    if(native){
      heading.append(progress);
      card.append(heading,days);
    }
    else card.append(heading,stat,progress,days,bottom);
    container.append(card);
  }
  const archived=state.habits.filter(h=>h.archived);
  $('archive').hidden=invalid||archived.length===0||!current;
  $('archive-count').textContent='('+archived.length+')';
  $('archived-habits').replaceChildren();
  for (const h of archived) {
    const row=node('div','archived-item');
    const name=node('span','',h.name+' · '+successfulWeeks(h,state.weekStart,today)+' başarılı hafta');
    const restore=node('button','','Geri al'); restore.type='button';
    restore.disabled=busy;
    restore.addEventListener('click',()=>commit(s=>archiveHabit(s,h.id,false)));
    row.append(name,restore); $('archived-habits').append(row);
  }
  publishWidget();
}
// The native widget journal is a crash-safe handoff, not another history store.
// Lock the current snapshot against widget taps, replay absolute marks into the
// authoritative browser state, then acknowledge only after localStorage saves.
function beginNativeSync() {
  if(!native||typeof native.beginWidgetSync!=='function')return null;
  lastWidgetSnapshot=null;
  const rawBatch=native.beginWidgetSync();
  if(!rawBatch)throw new Error('Widget kayıtları okunamadı. Değişiklik yapılmadı.');
  const batch=JSON.parse(rawBatch);
  if(typeof batch.revision!=='string'||!Array.isArray(batch.changes))throw new Error('Widget kayıtları doğrulanamadı.');
  return batch;
}
function acknowledgeNative(batch) {
  if(batch?.changes.length&&!native.acknowledgeWidgetMarks(batch.revision))
    throw new Error('Widget işaretleri kaydedildi; eşitleme henüz onaylanmadı. Uygulamayı tekrar aç.');
}
function syncWidgetMarks() {
  const batch=beginNativeSync();
  if(!batch?.changes.length)return false;
  const current=readRaw();
  const next=applyWidgetMarks(current===null?fresh():decode(current),batch.changes),encoded=encode(next);
  // Absolute desired values make recovery safe if the app stops between save
  // and acknowledgment, or if a normally equivalent replay follows a restart.
  localStorage.setItem(STORAGE_KEY,encoded);
  state=next;raw=encoded;invalid=false;storageAvailable=true;
  acknowledgeNative(batch);return true;
}
function refreshNativeMarks() {
  if(!native||busy)return;
  try{syncWidgetMarks();refreshDate();render();publishWidget(true);}
  catch(err){readState();render();showError(err instanceof Error?err.message:'Widget kayıtları eşitlenemedi.');}
}
function publishWidget(force=false) {
  if (!native || typeof native.publishWidgetSnapshot!=='function')return;
  try {
    const projection=widgetProjection(state,today,new Date().getTimezoneOffset(),
      document.documentElement.dataset.theme==='dark',!invalid);
    if(!invalid)projection.rollover=widgetRolloverPlan(state,today);
    const snapshot=JSON.stringify(projection);
    if (force || snapshot!==lastWidgetSnapshot) {
      if(native.publishWidgetSnapshot(snapshot))lastWidgetSnapshot=snapshot;
    }
  } catch { /* A widget projection failure must never affect habit data. */ }
}
function focusWidgetHabit() {
  if (!native || typeof native.takeFocusHabit!=='function')return;
  const id=native.takeFocusHabit();
  if(!id || !state.habits.some(h=>h.id===id&&!h.archived))return;
  historyMode='week';view=currentWeek();render();
  // Let a just-closed modal finish restoring its old focus before a
  // widget launch focuses today's control. Never steal focus from an open form.
  requestAnimationFrame(()=>{
    if($('editor').open)return;
    const card=Array.from($('habits').children).find(el=>el.dataset.id===id);
    card?.scrollIntoView({block:'nearest',behavior:'auto'});
    card?.querySelector('[aria-current="date"]')?.focus({preventScroll:true});
  });
}

function installHistorySelector() {
  const selector=node('div','history-selector');selector.setAttribute('role','group');selector.setAttribute('aria-label','Takvim görünümü');
  for(const [mode,label] of [['week','Haftalık'],['month','Aylık'],['year','Yıllık']]){
    const b=node('button','',label);b.type='button';b.dataset.historyMode=mode;
    b.addEventListener('click',()=>{
      historyMode=mode;
      if(mode==='week')view=currentWeek();else historyAnchor=periodOf(today,mode);
      render();
    });selector.append(b);
  }
  document.querySelector('.week-toolbar').before(selector);updateHistorySelector();
}
function updateHistorySelector(){
  for(const b of document.querySelectorAll('[data-history-mode]'))
    b.setAttribute('aria-pressed',String(b.dataset.historyMode===historyMode));
}
function navigatePeriod(direction){
  if(invalid)return;
  if(historyMode==='week'){
    const [first,last]=periodBounds('week');
    if(direction<0&&view<=first||direction>0&&view>=last)return;
    const next=addDays(view,direction*7);
    if(next<first||next>last)return;
    view=next;
  }else{
    const [first,last]=periodBounds(historyMode);
    if(direction<0&&historyAnchor<=first||direction>0&&historyAnchor>=last)return;
    const next=stepPeriod(historyAnchor,historyMode,direction);
    if(next<first||next>last)return;
    historyAnchor=next;
  }
  render();
}
const WEEK_LABELS=['Paz','Pzt','Sal','Çar','Per','Cum','Cmt'];
const MONTH_LABELS=['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'];
function renderHistory(){
  updateHistorySelector();
  const month=historyMode==='month',current=periodOf(today,historyMode),[earliest,latest]=periodBounds(historyMode);
  if(!historyAnchor)historyAnchor=current;
  if(historyAnchor<earliest)historyAnchor=earliest;
  if(historyAnchor>latest)historyAnchor=latest;
  $('week-title').textContent=month?format(historyAnchor,{month:'long',year:'numeric'}):historyAnchor.slice(0,4);
  $('week-range').textContent=month?'İşaretlenen günler':'Haftalar başlangıç yılına göre';
  $('week-range').hidden=false;
  $('previous').disabled=invalid||historyAnchor<=earliest;$('next').disabled=invalid||historyAnchor>=latest;
  $('previous').title=month?'Önceki ay':'Önceki yıl';$('next').title=month?'Sonraki ay':'Sonraki yıl';
  $('previous').setAttribute('aria-label',$('previous').title);$('next').setAttribute('aria-label',$('next').title);
  $('today').textContent='Bugün';$('today').hidden=historyAnchor===current;
  $('add').hidden=true;$('archive').hidden=true;
  $('week-start').value=String(state.weekStart);$('week-start').disabled=invalid||busy;
  $('export').disabled=!storageAvailable||(invalid&&raw===null);$('import').disabled=!storageAvailable||busy||nativeImporting;
  const list=$('habits');list.replaceChildren();list.classList.remove('weekly-matrix');
  list.setAttribute('aria-label',month?'Aylık alışkanlık geçmişi':'Yıllık alışkanlık geçmişi');
  const rows=invalid||historyAnchor>current?[]:state.habits.map(h=>({h,p:month?monthHistory(h,historyAnchor,today,state.weekStart):annualHistory(h,historyAnchor,today,state.weekStart)})).filter(x=>x.p.visible);
  $('summary').textContent=invalid?'Kayıtlar korunuyor.':rows.length?rows.length+' alışkanlık':'Bu dönemde kayıt yok';
  if(!rows.length){list.append(node('div','empty',invalid?'Kayıtları kurtar':historyAnchor>current?'Bu dönem henüz gelmedi.':'Henüz gösterilecek geçmiş yok.'));return;}
  for(const {h,p} of rows){
    const card=node('article','habit history-card');card.dataset.id=h.id;
    const title=node('div','history-card-heading');title.append(node('h3','',h.name+(h.archived?' · Arşivde':'')));
    title.append(node('p','history-stat',month?p.marked+' gün':h.archived?p.successful+' başarılı hafta · '+p.marked+' gün':p.closedSuccessful+'/'+p.closedTracked+' tamamlanan hafta · '+p.marked+' gün'));
    card.append(title);
    if(month){
      const grid=node('div','month-grid');grid.setAttribute('role','list');grid.setAttribute('aria-label',h.name+' ay görünümü');
      for(let i=0;i<7;i++)grid.append(node('span','history-weekday',WEEK_LABELS[(state.weekStart+i)%7]));
      grid.append(node('span','history-weekday','Hedef'));
      for(const [index,cell] of p.cells.entries()){
        const el=node('span','history-day '+cell.status,cell.day?String(Number(cell.day.slice(-2))):'');
        if(cell.day){
          el.setAttribute('role','listitem');
          const status={done:'tamamlandı',open:'işaretlenmedi',future:'henüz gelmedi',untracked:'kayıt yok'}[cell.status];
          const label=format(cell.day,{day:'numeric',month:'long',year:'numeric'})+' · '+status;
          el.setAttribute('aria-label',label);el.title=label;
          if(cell.status==='done')el.append(node('span','history-mark','✓'));
          if(cell.day===today)el.classList.add('current-day');
        }else el.setAttribute('aria-hidden','true');
        grid.append(el);
        if(index%7===6){
          const w=p.weeks[Math.floor(index/7)],visible=!['future','untracked'].includes(w.status);
          const score=node('span','month-week-score '+w.status,visible?(w.status==='paused'?'Ⅱ':w.count+'/'+w.target):'');
          if(visible){const label=format(w.week,{day:'numeric',month:'short'})+' – '+format(w.last,{day:'numeric',month:'short'})+' · '+(w.status==='paused'?'Duraklatıldı':'Haftalık hedef '+w.count+'/'+w.target);score.title=label;score.setAttribute('aria-label',label);}
          grid.append(score);
        }
      }
      card.append(grid);
    }else{
      const yearGrid=node('div','annual-grid');yearGrid.setAttribute('aria-label',h.name+' yıllık hedef haftaları');
      const detailLines=[];
      for(let m=1;m<=12;m++){
        const box=node('div','annual-month');
        box.append(node('span','history-weekday',MONTH_LABELS[m-1]));
        const weeks=node('div','annual-weeks');weeks.setAttribute('role','list');
        for(const w of p.weeks.filter(x=>Number(x.week.slice(5,7))===m)){
          const symbols={goal:'✓',partial:'·',current:'●',recorded:'◦',paused:'Ⅱ',future:'',untracked:''};
          const el=node('span','annual-week '+w.status,symbols[w.status]);
          const terms={goal:'hedef tamamlandı',partial:'hedef tamamlanmadı',current:'devam ediyor',recorded:'arşivde kayıtlı',paused:'duraklatıldı',future:'henüz gelmedi',untracked:'kayıt yok'};
          const label=format(w.week,{day:'numeric',month:'short'})+' – '+format(w.last,{day:'numeric',month:'short'})+' · '+terms[w.status]+(['goal','partial','current','recorded'].includes(w.status)?' '+w.count+'/'+w.target:'');
          el.setAttribute('role','listitem');el.setAttribute('aria-label',label);el.title=label;weeks.append(el);
          if(!['future','untracked'].includes(w.status))detailLines.push(label);
        }
        box.append(weeks);yearGrid.append(box);
      }
      card.append(yearGrid);
      if(p.current&&!h.archived)card.append(node('p','history-current','Bu hafta: '+(p.current.status==='paused'?'Duraklatıldı':p.current.count+'/'+p.current.target)));
      card.append(node('p','history-legend','✓ Hedef tamam · ● Devam ediyor · · Tamamlanmadı · Ⅱ Duraklatıldı'));
      if(detailLines.length){
        const detail=node('details','annual-details');detail.append(node('summary','','Hafta ayrıntıları'));
        const lines=node('ul','annual-detail-list');for(const line of detailLines)lines.append(node('li','',line));
        detail.append(lines);card.append(detail);
      }
    }
    list.append(card);
  }
}
function refreshDate() {
  const newDay=dateKey();
  if(newDay===today)return;
  const wasCurrent=view===currentWeek();
  const wasHistoryCurrent=historyMode!=='week'&&historyAnchor===periodOf(today,historyMode);
  today=newDay;
  if(wasCurrent)view=currentWeek();
  if(wasHistoryCurrent)historyAnchor=periodOf(today,historyMode);
  render();
}
async function locked(fn) {
  return navigator.locks?.request ? navigator.locks.request(STORAGE_KEY,fn) : fn();
}
async function commit(update,{restore=false,expected=raw}={}) {
  if(busy||(!restore&&invalid))return false;
  busy=true;
  let ok=false;
  try {
    await locked(()=>{
      // Another open tab may have updated this key since the view was drawn.
      // Never silently overwrite that tab. Navigator Locks serializes on browsers
      // supporting it; others have an optimistic stale-state check.
      // New widget marks may arrive while the app is backgrounded or the picker is open.
      // Reconcile first; the existing optimistic revision check makes the user retry
      // rather than overwrite marks with a stale form. A damaged store may be repaired
      // with a confirmed valid backup only if pending marks can be safely applied.
      let recoveryBatch=null;
      if(restore&&invalid)recoveryBatch=beginNativeSync();else syncWidgetMarks();
      const current=readRaw();
      if(current!==expected)throw new Error('Başka bir sekmede kayıt değişti. Ekranı yeniledim; işlemi tekrar dene.');
      const base=restore ? null : current===null ? fresh() : decode(current);
      const candidate=update(base), next=recoveryBatch?.changes.length?applyWidgetMarks(candidate,recoveryBatch.changes):candidate, encoded=encode(next);
      // Projection is not a second habit store. Invalidate it before an
      // authoritative write so process death cannot leave a falsely fresh view.
      if(native && typeof native.invalidateWidgetSnapshot==='function'){
        try{native.invalidateWidgetSnapshot();lastWidgetSnapshot=null;}catch{}
      }
      localStorage.setItem(STORAGE_KEY,encoded);
      state=next; raw=encoded; invalid=false; storageAvailable=true;
      acknowledgeNative(recoveryBatch);
      showError(''); notice(''); ok=true;
    });
  } catch(err) {
    readState();
    const message=err instanceof Error?err.message:'Kayıt yapılamadı.';
    showError(message);
    if($('editor').open)editorError(message);
  } finally {
    busy=false; render();
  }
  return ok;
}

function makeId() {
  if(globalThis.crypto?.randomUUID)return crypto.randomUUID();
  const bits=new Uint32Array(4); crypto.getRandomValues(bits);
  return Array.from(bits,n=>n.toString(16).padStart(8,'0')).join('');
}
function refreshEditorDetail(h){
  const el=$('matrix-detail');el.hidden=!h;
  if(el.hidden)return;
  const p=weekProgress(h,view,today),previous=addDays(view,-7);
  const selected=view===currentWeek()?'Bu hafta':'Seçili hafta';
  let line=selected+': '+p.count+'/'+p.target+' · '+(p.paused?'Duraklatıldı':p.achieved?'Hedef tamamlandı':p.remaining+' gün kaldı');
  if(previous>='1899-12-25'&&h.created<=addDays(previous,6))line+=' · Önceki hedef: '+targetAt(h,previous)+'/7';
  line+=' · '+successfulWeeks(h,state.weekStart,today)+' başarılı hafta';
  const next=addDays(currentWeek(),7),currentTarget=targetAt(h,currentWeek()),nextTarget=targetAt(h,next);
  if(nextTarget!==currentTarget)line+=' · Gelecek hafta: '+nextTarget+'/7';
  el.textContent=line;
}
function showTargetPlan(h,scope,keepEdited=false) {
  const value=Number($('habit-target').value), changed=keepEdited&&editorPlan&&value!==editorPlan.target;
  editorPlan=h?targetPlan(h,today,state.weekStart,scope):null;
  $('habit-target').value=String(changed?value:editorPlan?.target??4);
  $('target-info').hidden=!h;
  if(!editorPlan)return;
  const date=format(editorPlan.effective,{day:'numeric',month:'long',year:'numeric'});
  $('target-info').textContent='Hedefin geçerli olacağı hafta: '+date+'. '+(scope==='current'?'Önceki haftalar korunur.':'Bu hafta ve geçmiş korunur.');
  if(scope==='current'||scope==='next') {
    const upcoming=h.targets.filter(t=>t.from>editorPlan.from)[0];
    if(upcoming) {
      const boundary=weekOf(upcoming.from,state.weekStart);
      const effective=boundary===upcoming.from?boundary:addDays(boundary,7);
      $('target-info').textContent+=' Daha sonraki hedef ('+format(effective,{day:'numeric',month:'short'})+': '+targetAt(h,effective)+'/7) korunur.';
    }
  }
}
$('target-scope').addEventListener('change',()=>{
  const h=state.habits.find(h=>h.id===editId);
  if(h)showTargetPlan(h,$('target-scope').value,true);
});
function openEditor(id=null,opener=$('add')) {
  if(invalid||busy)return;
  editId=id; returnFocus=opener;
  const h=id && state.habits.find(h=>h.id===id);
  $('editor-title').textContent=h?'Alışkanlığı düzenle':'Alışkanlık ekle';
  $('habit-name').value=h?.name||''; $('habit-note').value=h?.note||'';
  $('target-scope-label').hidden=$('target-scope').hidden=!h;
  $('target-scope').value='current';
  showTargetPlan(h,'current');
  $('archive-button').hidden=!h;
  pauseStart=h&&view===currentWeek()&&today>=h.created&&today>=(h.days.at(-1)??today)?currentWeek():null;
  $('pause-button').hidden=!pauseStart;
  if(pauseStart)$('pause-button').textContent=pausedAt(h,pauseStart)?'Bu haftayı sürdür':'Bu haftayı duraklat';
  refreshEditorDetail(h);editorError(''); $('editor').showModal();
  if(native&&h)$('editor-title').focus();else $('habit-name').focus();
}
$('add').addEventListener('click',()=>openEditor());
$('cancel').addEventListener('click',()=>$('editor').close());
$('editor').addEventListener('close',()=>{returnFocus?.isConnected ? returnFocus.focus() : $('add').focus(); editId=null;});
$('habit-form').addEventListener('submit',async e=>{
  e.preventDefault();
  refreshDate();
  const values={name:$('habit-name').value.trim(),note:$('habit-note').value.trim(),target:Number($('habit-target').value)};
  if(!values.name){editorError('Alışkanlığın adını yaz.');$('habit-name').focus();return;}
  const id=editId;
  if (editorPlan) {
    values.targetChanged=values.target!==editorPlan.target;
    values.targetScope=$('target-scope').value;
    values.expectedTargetFrom=editorPlan.from;
  }
  if(await commit(s=>id?editHabit(s,id,values,today):addHabit(s,values,today,makeId()))){
    if(!id){view=currentWeek();render();}
    $('editor').close();
  }
});
$('pause-button').addEventListener('click',async()=>{
  const h=state.habits.find(h=>h.id===editId),start=pauseStart;
  refreshDate();
  if(!h||!start||start!==currentWeek()){editorError('Hafta değişti. Formu kapatıp tekrar aç.');return;}
  const paused=!pausedAt(h,start);
  if(!confirm(paused?'Bu hafta hedef olarak sayılmayacak. İşaretler korunur. Duraklatılsın mı?':'Bu hafta yeniden hedef olarak sayılacak. Sürdürülsün mü?'))return;
  if(await commit(s=>setWeekPaused(s,h.id,dateKey(),paused,start))){
    $('pause-button').textContent=paused?'Bu haftayı sürdür':'Bu haftayı duraklat';
    refreshEditorDetail(state.habits.find(x=>x.id===h.id));
    editorError('');
  }
});
$('archive-button').addEventListener('click',async()=>{
  const h=state.habits.find(h=>h.id===editId);
  if(!h||!confirm(h.name+' arşivlensin mi? Tarih kayıtları korunacak; istediğinde geri alabilirsin.'))return;
  if(await commit(s=>archiveHabit(s,h.id,true)))$('editor').close();
});
$('previous').addEventListener('click',()=>navigatePeriod(-1));
$('next').addEventListener('click',()=>navigatePeriod(1));
$('today').addEventListener('click',()=>{
  if(historyMode==='week')view=currentWeek();else historyAnchor=periodOf(today,historyMode);
  render();
});
$('week-start').addEventListener('change',async()=>{
  const next=Number($('week-start').value), tracked=state.habits.some(h=>h.days.length||h.targets.length>1||h.pauses.length);
  if(tracked&&!confirm('Hafta başlangıcı değişirse geçmiş haftaların toplamı ve başarılı hafta sayısı yeniden hesaplanır. İşaretlediğin tarihler ve hedef ve duraklatma kayıt tarihleri korunacak; hedefler yeni hafta başlangıcına göre devreye girecek. Devam edilsin mi?')) {
    $('week-start').value=String(state.weekStart);return;
  }
  if(await commit(s=>changeWeekStart(s,next,tracked))){view=currentWeek();render();}
});
function download(text, name) {
  if (native) {
    if (!native.beginExport(name)) throw new Error('Bir dosya işlemi zaten açık.');
    // Keep bridge calls small even for a 2 MB backup; join before UTF-8 encoding.
    for (let i=0;i<text.length;i+=32768)
      if (!native.exportChunk(text.slice(i,i+32768))) throw new Error('Yedek 2 MB sınırını aşıyor.');
    if (!native.finishExport()) throw new Error('Yedek 2 MB sınırını aşıyor.');
    return;
  }
  const object=URL.createObjectURL(new Blob([text],{type:'application/json'}));
  const a=document.createElement('a');a.href=object;a.download=name;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(object),3000);
}
$('export').addEventListener('click',()=>{
  try{
    // Native export includes all direct widget marks saved before this request.
    if(native&&!invalid){syncWidgetMarks();render();}
    const current=readRaw(), suffix=invalid?'kurtarma':'yedek';
    if(current!==raw)throw new Error('Başka bir sekmede kayıt değişti. Yedeği tekrar indir.');
    download(current===null?encode(fresh()):current,'4-7-'+suffix+'-'+dateKey()+'.json');
    if(!native&&!invalid){try{localStorage.setItem(backupKey,new Date().toISOString());refreshBackupLabel();}catch{notice('Yedek indirme isteği başlatıldı; zamanı kaydedilemedi.');}}
  }catch(err){readState();showError(err.message);render();}
});
$('import').addEventListener('click',()=>{
  // Capture the revision after native widget reconciliation, before opening the picker.
  if(native&&!invalid)try{syncWidgetMarks();render();}catch(err){showError(err.message);return;}
  pickerRevision={raw};
  if(native){nativeImporting=true;nativeChunks=[];nativeLength=0;render();native.openBackup();}
  else $('backup-file').click();
});
$('backup-file').addEventListener('cancel',()=>{pickerRevision=null;});
$('backup-file').addEventListener('change',async()=>{
  const expected=pickerRevision?pickerRevision.raw:raw;
  pickerRevision=null;
  const file=$('backup-file').files[0];$('backup-file').value='';
  if(!file)return;
  try{
    if(file.size>MAX_BACKUP)throw new Error('Yedek 2 MB sınırını aşıyor.');
    await restoreBackup(await file.text(),expected);
  }catch(err){showError(err.message);}
});
async function restoreBackup(text,expected) {
  const candidate=decode(text);
  const describe=s=>{
    const latest=s.habits.map(h=>h.days.at(-1)).filter(Boolean).sort().at(-1);
    return s.habits.length+' alışkanlık'+(latest?' · son işaret '+format(latest,{day:'numeric',month:'short',year:'numeric'}):' · henüz işaret yok');
  };
  let previous='okunamadı';try{previous=describe(expected===null?fresh():decode(expected));}catch{}
  if(!confirm('Mevcut: '+previous+'\nYedek: '+describe(candidate)+'\nBu işlem mevcut kayıtların yerine yedeği koyacak. Önce mevcut yedeği indirmen önerilir. Devam edilsin mi?'))return;
  if(await commit(()=>candidate,{restore:true,expected})){historyMode='week';view=currentWeek();render();notice('Yedek doğrulandı ve yüklendi.');}
}
installHistorySelector();
if(native) {
  document.documentElement.dataset.platform='android';
  document.querySelector('.identity p').hidden=true;
  document.querySelector('footer').hidden=true;
  $('week-info').hidden=true;
  const note=document.querySelector('.settings-content > p:last-child');
  note.textContent='Kayıtlar bu cihazda. Uygulamayı silmeden önce yedek al.';
  note.after(node('p','muted small','Yöntem: Burak Tamaç · 4/7 Android '+(typeof native.appVersion==='function'?native.appVersion():'pilot')));
  $('export').textContent='Yedeği kaydet';
  window.fourSevenExportSaved=()=>{
    try{localStorage.setItem(backupKey,new Date().toISOString());refreshBackupLabel();}
    catch{notice('Yedek kaydedildi ancak tarihi kaydedilemedi.');}
  };
  window.fourSevenImportCancelled=message=>{
    pickerRevision=null;nativeImporting=false;nativeChunks=[];nativeLength=0;render();
    if(message)showError(message);
  };
  window.fourSevenImportChunk=chunk=>{
    if(!nativeImporting || !pickerRevision)return false;
    nativeLength+=chunk.length;
    if(nativeLength>MAX_BACKUP){window.fourSevenImportCancelled('Yedek 2 MB sınırını aşıyor.');return false;}
    nativeChunks.push(chunk);return true;
  };
  window.fourSevenImportFinished=async()=>{
    if(!nativeImporting || !pickerRevision)return;
    const expected=pickerRevision.raw,text=nativeChunks.join('');
    window.fourSevenImportCancelled('');
    try{await restoreBackup(text,expected);}catch(err){showError(err.message);}
  };
  window.fourSevenRefreshDate=()=>{refreshNativeMarks();focusWidgetHabit();};
  window.fourSevenFocusFromWidget=focusWidgetHabit;
  window.fourSevenBack=()=>{
    if($('editor').open){$('editor').close();return true;}
    for(const id of ['settings','archive'])if($(id).open){$(id).open=false;return true;}
    if(historyMode!=='week'||view!==currentWeek()){historyMode='week';view=currentWeek();render();return true;}
    return false;
  };
}
window.addEventListener('storage',e=>{
  if(e.key===STORAGE_KEY||e.key===null){readState();render();if($('editor').open){editorError('Başka bir sekmede kayıt değişti. Formu kapatıp tekrar aç.');$('editor').close();}}
  if(e.key===themeKey)initializeTheme();
});
window.addEventListener('focus',native?refreshNativeMarks:refreshDate);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){if(native)refreshNativeMarks();else refreshDate();}});
setInterval(refreshDate,60000);

initializeTheme(); readState();
let widgetStartupError='';
try{syncWidgetMarks();}catch(err){widgetStartupError=err instanceof Error?err.message:'Widget kayıtları eşitlenemedi.';}
view=currentWeek(); render();focusWidgetHabit();if(widgetStartupError)showError(widgetStartupError);
if(!native && 'serviceWorker' in navigator && location.protocol!=='file:'){
  navigator.serviceWorker.register('./sw.js').catch(()=>notice('Çevrimdışı kurulum tamamlanamadı. Bağlantı varken sayfayı yeniden aç.'));
}
