import {STORAGE_KEY,MAX_BACKUP,dateKey,weekOf,weekDates,addDays,fresh,decode,encode,addHabit,editHabit,toggleDay,
        archiveHabit,changeWeekStart,weekProgress,successfulWeeks,targetAt,targetPlan,widgetProjection} from './model.mjs';

const $ = id => document.getElementById(id);
const format = (key, options) => new Intl.DateTimeFormat('tr-TR',{...options,timeZone:'UTC'}).format(new Date(key+'T00:00:00Z'));
const themeKey = 'cisey.4-7.theme';
const native = globalThis.FourSevenNative || null;
let nativeImporting=false, nativeChunks=[], nativeLength=0;
let lastWidgetSnapshot=null;
let state = fresh(), raw = null, invalid = false, storageAvailable = true, editId = null, returnFocus = null;
let today = dateKey(), view = weekOf(today,1), busy = false;
let editorPlan = null, pickerRevision = null;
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
function normalizeView() {
  if (view>currentWeek()) view=currentWeek();
  if (view<earliestStart()) view=earliestStart();
  view=weekOf(view,state.weekStart);
}
function render() {
  normalizeView();
  const last=addDays(view,6), current=view===currentWeek();
  $('week-title').textContent=current?'Bu hafta':'Geçmiş hafta';
  $('week-range').textContent=view.slice(0,4)===last.slice(0,4)?
    format(view,{day:'numeric',month:'long'})+' – '+format(last,{day:'numeric',month:'long',year:'numeric'}):
    format(view,{day:'numeric',month:'short',year:'numeric'})+' – '+format(last,{day:'numeric',month:'short',year:'numeric'});
  $('previous').disabled=view<=earliestStart()||invalid;
  $('next').disabled=current||invalid;
  $('today').hidden=current;
  $('add').disabled=invalid||busy;
  $('week-start').value=String(state.weekStart); $('week-start').disabled=invalid||busy;
  $('export').disabled=(!storageAvailable || (invalid && raw===null));
  $('import').disabled=!storageAvailable||busy||nativeImporting;
  const active=state.habits.filter(h=>!h.archived && h.targets[0].from<=last);
  const completed=active.filter(h=>weekProgress(h,view,today).achieved).length;
  $('summary').textContent=invalid?'Kayıtlar korunuyor.':active.length?completed+' / '+active.length+' hedef tamamlandı':'Henüz alışkanlık yok';
  const container=$('habits');
  container.replaceChildren();
  if (invalid) {
    const empty=node('div','empty'); empty.append(node('h3','','Kayıtları kurtar'),node('p','','Ayarlar ve yedek bölümünden yedeğini alabilirsin.')); container.append(empty);
  } else if (!active.length) {
    const empty=node('div','empty');
    empty.append(node('h3','',current?'İlk alışkanlığını ekle':'Bu hafta aktif alışkanlık yok'),
      node('p','',current?'Örneğin: haftada dört gün Arapça çalış.':'Diğer haftalara bakabilirsin.'));
    container.append(empty);
  }
  if (!invalid) for (const h of active) {
    const card=node('article','habit'); card.dataset.id=h.id;
    const heading=node('div','habit-heading'), names=node('div');
    names.append(node('h3','',h.name));
    if(h.note) names.append(node('p','',h.note));
    const edit=node('button','habit-edit','Düzenle'); edit.type='button';
    edit.dataset.edit=h.id; edit.setAttribute('aria-label',h.name+' alışkanlığını düzenle');
    edit.disabled=busy; edit.addEventListener('click',()=>openEditor(h.id,edit));
    heading.append(names,edit);
    const prog=weekProgress(h,view,today), stat=node('div','status-line');
    stat.append(node('span','count',prog.count+'/'+prog.target),node('span','status'+(prog.achieved?' achieved':''),prog.achieved?'✓ Hedef tamamlandı':prog.remaining+' gün kaldı'));
    const days=node('div','day-grid');
    for (const day of weekDates(view)) {
      const done=h.days.includes(day);
      const btn=node('button','day'+(day===today?' today':'')); btn.type='button';
      btn.dataset.day=day; btn.dataset.habit=h.id;
      btn.setAttribute('aria-pressed',String(done)); btn.setAttribute('aria-label',h.name+' · '+format(day,{weekday:'long',day:'numeric',month:'long',year:'numeric'})+(done?' · tamamlandı':' · işaretlenmedi'));
      if(day===today)btn.setAttribute('aria-current','date');
      btn.disabled=day< h.targets[0].from || day>today || busy;
      btn.append(node('span','weekday',format(day,{weekday:'short'}).replace('.','').slice(0,3)),
        node('span','date',String(Number(day.slice(-2)))),node('span','symbol',done?'✓':day===today?'●':'·'));
      btn.addEventListener('click',async()=>{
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
    card.append(heading,stat,days,bottom); container.append(card);
  }
  const archived=state.habits.filter(h=>h.archived);
  $('archive').hidden=invalid||archived.length===0;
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
function publishWidget(force=false) {
  if (!native || typeof native.publishWidgetSnapshot!=='function')return;
  try {
    const snapshot=JSON.stringify(widgetProjection(state,today,new Date().getTimezoneOffset(),
      document.documentElement.dataset.theme==='dark',!invalid));
    if (force || snapshot!==lastWidgetSnapshot) {
      if(native.publishWidgetSnapshot(snapshot))lastWidgetSnapshot=snapshot;
    }
  } catch { /* A widget projection failure must never affect habit data. */ }
}
function focusWidgetHabit() {
  if (!native || typeof native.takeFocusHabit!=='function')return;
  const id=native.takeFocusHabit();
  if(!id || !state.habits.some(h=>h.id===id&&!h.archived))return;
  view=currentWeek();render();
  const card=Array.from($('habits').children).find(el=>el.dataset.id===id);
  card?.scrollIntoView({block:'nearest',behavior:'auto'});
  card?.querySelector('[aria-current="date"]')?.focus({preventScroll:true});
}

function refreshDate() {
  const newDay=dateKey();
  if(newDay===today)return;
  const wasCurrent=view===currentWeek();
  today=newDay;
  if(wasCurrent)view=currentWeek();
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
      const current=readRaw();
      if(current!==expected)throw new Error('Başka bir sekmede kayıt değişti. Ekranı yeniledim; işlemi tekrar dene.');
      const base=restore ? null : current===null ? fresh() : decode(current);
      const next=update(base), encoded=encode(next);
      // Projection is not a second habit store. Invalidate it before an
      // authoritative write so process death cannot leave a falsely fresh view.
      if(native && typeof native.invalidateWidgetSnapshot==='function'){
        try{native.invalidateWidgetSnapshot();lastWidgetSnapshot=null;}catch{}
      }
      localStorage.setItem(STORAGE_KEY,encoded);
      state=next; raw=encoded; invalid=false; storageAvailable=true;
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
function openEditor(id=null,opener=$('add')) {
  if(invalid||busy)return;
  editId=id; returnFocus=opener;
  const h=id && state.habits.find(h=>h.id===id);
  $('editor-title').textContent=h?'Alışkanlığı düzenle':'Alışkanlık ekle';
  $('habit-name').value=h?.name||''; $('habit-note').value=h?.note||'';
  editorPlan=h?targetPlan(h,today,state.weekStart):null;
  $('habit-target').value=String(editorPlan?.target??4);
  $('target-info').hidden=!h;
  if (editorPlan) {
    const effectiveTarget=targetAt(h,editorPlan.effective);
    $('target-info').textContent='Hedefin geçerli olacağı hafta: '+format(editorPlan.effective,{day:'numeric',month:'long',year:'numeric'})+'. Sonraki kayıtlar korunur.';
    if (editorPlan.pending && h.targets.some(t=>t.from>editorPlan.from && t.from<=editorPlan.effective)) $('target-info').textContent+=' Düzenlenen kayıt: '+format(editorPlan.from,{day:'numeric',month:'short'})+'. Bu haftada daha sonraki hedef kaydı geçerli: '+effectiveTarget+'/7.';
  } $('archive-button').hidden=!h;
  editorError(''); $('editor').showModal(); $('habit-name').focus();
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
    values.expectedTargetFrom=editorPlan.from;
  }
  if(await commit(s=>id?editHabit(s,id,values,today):addHabit(s,values,today,makeId()))){
    if(!id){view=currentWeek();render();}
    $('editor').close();
  }
});
$('archive-button').addEventListener('click',async()=>{
  const h=state.habits.find(h=>h.id===editId);
  if(!h||!confirm(h.name+' arşivlensin mi? Tarih kayıtları korunacak; istediğinde geri alabilirsin.'))return;
  if(await commit(s=>archiveHabit(s,h.id,true)))$('editor').close();
});
$('previous').addEventListener('click',()=>{view=addDays(view,-7);render();});
$('next').addEventListener('click',()=>{view=addDays(view,7);render();});
$('today').addEventListener('click',()=>{view=currentWeek();render();});
$('week-start').addEventListener('change',async()=>{
  const next=Number($('week-start').value), tracked=state.habits.some(h=>h.days.length||h.targets.length>1);
  if(tracked&&!confirm('Hafta başlangıcı değişirse geçmiş haftaların toplamı ve başarılı hafta sayısı yeniden hesaplanır. İşaretlediğin tarihler ve hedef kayıt tarihleri korunacak; hedefler yeni hafta başlangıcına göre devreye girecek. Devam edilsin mi?')) {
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
    const current=readRaw(), suffix=invalid?'kurtarma':'yedek';
    if(current!==raw)throw new Error('Başka bir sekmede kayıt değişti. Yedeği tekrar indir.');
    download(current===null?encode(fresh()):current,'4-7-'+suffix+'-'+dateKey()+'.json');
  }catch(err){readState();showError(err.message);render();}
});
$('import').addEventListener('click',()=>{
  // Capture the revision before the native picker opens, not after reading.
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
  if(!confirm('Yedekte '+candidate.habits.length+' alışkanlık var. Bu işlem mevcut kayıtların yerine yedeği koyacak. Önce mevcut yedeği indirmen önerilir. Devam edilsin mi?'))return;
  if(await commit(()=>candidate,{restore:true,expected})){view=currentWeek();render();notice('Yedek doğrulandı ve yüklendi.');}
}
if(native) {
  document.documentElement.dataset.platform='android';
  document.querySelector('.identity p').hidden=true;
  document.querySelector('footer').hidden=true;
  $('week-info').hidden=true;
  const note=document.querySelector('.settings-content > p:last-child');
  note.textContent='Kayıtlar bu cihazda. Uygulamayı silmeden önce yedek al.';
  note.after(node('p','muted small','Yöntem: Burak Tamaç · 4/7 Android pilot'));
  $('export').textContent='Yedeği kaydet';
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
  window.fourSevenRefreshDate=()=>{refreshDate();publishWidget(true);focusWidgetHabit();};
  window.fourSevenFocusFromWidget=focusWidgetHabit;
  window.fourSevenBack=()=>{
    if($('editor').open){$('editor').close();return true;}
    for(const id of ['settings','archive'])if($(id).open){$(id).open=false;return true;}
    if(view!==currentWeek()){view=currentWeek();render();return true;}
    return false;
  };
}
window.addEventListener('storage',e=>{
  if(e.key===STORAGE_KEY||e.key===null){readState();render();if($('editor').open){editorError('Başka bir sekmede kayıt değişti. Formu kapatıp tekrar aç.');$('editor').close();}}
  if(e.key===themeKey)initializeTheme();
});
window.addEventListener('focus',refreshDate);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refreshDate();});
setInterval(refreshDate,60000);

initializeTheme(); readState(); view=currentWeek(); render();focusWidgetHabit();
if(!native && 'serviceWorker' in navigator && location.protocol!=='file:'){
  navigator.serviceWorker.register('./sw.js').catch(()=>notice('Çevrimdışı kurulum tamamlanamadı. Bağlantı varken sayfayı yeniden aç.'));
}
