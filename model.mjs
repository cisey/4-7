// Local calendar math uses ISO date keys and UTC arithmetic, never UTC timestamps for "today".
const DAY = 86400000;
export const SCHEMA = 2;
export const STORAGE_KEY = 'cisey.4-7.state.v1';
export const MAX_BACKUP = 2_000_000;
export function dateKey(date = new Date()) {
  return [String(date.getFullYear()).padStart(4, '0'), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
}
export function isDateKey(key) {
  if (typeof key !== 'string' || !/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(key) || key < '1899-12-25') return false;
  const date = new Date(key + 'T00:00:00Z');
  return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === key;
}
function asDate(key) {
  if (!isDateKey(key)) throw new Error('Tarih geçersiz.');
  return new Date(key + 'T00:00:00Z');
}
export function addDays(key, n) {
  return new Date(asDate(key).getTime() + n * DAY).toISOString().slice(0, 10);
}
export function weekOf(key, start = 1) {
  const day = asDate(key).getUTCDay();
  return addDays(key, -((day - start + 7) % 7));
}
export function weekDates(start) { return Array.from({length: 7}, (_, i) => addDays(start, i)); }
export function fresh() { return {version: SCHEMA, weekStart: 1, habits: []}; }
const integer = (x, min, max) => Number.isInteger(x) && x >= min && x <= max;
const goodText = (s, max, empty = false) => typeof s === 'string' && s.length <= max && s === s.trim() && (empty || s.length > 0);
const record = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const exact = (x, keys) => record(x) && Object.keys(x).length === keys.length && keys.every(k => Object.hasOwn(x, k));
function demand(ok) { if (!ok) throw new Error('Yedek biçimi veya içindeki kayıtlar geçersiz. Mevcut veriler değiştirilmedi.'); }
export function validate(input) {
  demand(exact(input, ['version','weekStart','habits']) && [1,SCHEMA].includes(input.version) &&
    [0,1].includes(input.weekStart) && Array.isArray(input.habits) && input.habits.length <= 500);
  const ids = new Set();
  const habits = input.habits.map(h => {
    demand(exact(h, ['id','name','note','created','archived','targets','days',...(input.version===SCHEMA?['pauses']:[])]) &&
      typeof h.id === 'string' && /^[A-Za-z0-9_-]{1,80}$/.test(h.id) && !ids.has(h.id) &&
      goodText(h.name, 80) && goodText(h.note, 120, true) && isDateKey(h.created) && h.created >= '1900-01-01' &&
      typeof h.archived === 'boolean' && Array.isArray(h.targets) && h.targets.length >= 1 &&
      h.targets.length <= 6000 && Array.isArray(h.days) && h.days.length <= 36500);
    ids.add(h.id);
    let last = '';
    const targets = h.targets.map((t, i) => {
      demand(exact(t,['from','target']) && isDateKey(t.from) && integer(t.target,1,7) &&
        t.from > last && (i !== 0 || (t.from <= h.created && t.from >= '1899-12-31' && t.from >= addDays(h.created,-6))));
      last = t.from;
      return {from:t.from,target:t.target};
    });
    last = '';
    const days = h.days.map(d => {
      demand(isDateKey(d) && d >= targets[0].from && d > last);
      last = d; return d;
    });
    const pauses=input.version===1?[]:h.pauses;
    demand(Array.isArray(pauses)&&pauses.length<=6000);
    last='';
    for(const day of pauses){demand(isDateKey(day)&&day>=addDays(h.created,-6)&&day>last);last=day;}
    return {id:h.id,name:h.name,note:h.note,created:h.created,archived:h.archived,targets,days,pauses:[...pauses]};
  });
  return {version:SCHEMA,weekStart:input.weekStart,habits};
}
export function decode(raw) {
  if (typeof raw !== 'string' || new TextEncoder().encode(raw).byteLength > MAX_BACKUP) throw new Error('Yedek dosyası çok büyük veya okunamıyor.');
  let input; try { input = JSON.parse(raw); } catch { throw new Error('JSON yedeği okunamadı. Mevcut veriler değiştirilmedi.'); }
  return validate(input);
}
export function encode(state) {
  const raw = JSON.stringify(validate(state));
  if (new TextEncoder().encode(raw).byteLength > MAX_BACKUP) throw new Error('Veri sınırına ulaşıldı. Önce bir yedek alın.');
  return raw;
}
export function targetAt(h, start) {
  return h.targets.reduce((n, t) => t.from <= start ? t.target : n, h.targets[0].target);
}
export function countWeek(h, start, today = null) {
  const valid = new Set(h.days);
  return weekDates(start).filter(d => valid.has(d) && (today === null || d <= today)).length;
}
export function pausedAt(h,start) { return (h.pauses??[]).some(d=>d>=start&&d<=addDays(start,6)); }
export function weekProgress(h, start, today = null) {
  const target = targetAt(h, start), count = countWeek(h, start, today);
  if(pausedAt(h,start))return {count,target,remaining:0,achieved:false,paused:true};
  return {count,target,remaining:Math.max(0,target-count),achieved:count>=target};
}
export function successfulWeeks(h, startDay, today) {
  // Weeks without completions cannot be successes (all goals are >= 1).
  const counts = new Map();
  for (const day of h.days) {
    if (day > today) continue;
    const week = weekOf(day,startDay);
    counts.set(week,(counts.get(week)||0)+1);
  }
  let successes=0;
  for (const [week,count] of counts) if (!pausedAt(h,week)&&count>=targetAt(h,week)) successes++;
  return successes;
}
export function addHabit(state, values, today, id) {
  const next = validate(state);
  const name = values.name.trim(), note = values.note.trim();
  demand(!next.habits.some(h => h.id === id) && integer(values.target,1,7) && isDateKey(today));
  next.habits.push({id,name,note,created:today,archived:false,targets:[{from:weekOf(today,next.weekStart),target:values.target}],days:[],pauses:[]});
  return validate(next);
}
// Target records keep their original dates when the calendar grouping changes.
// A dated record first applies to the selected week boundary on or after its date.
export function targetPlan(h, today, weekStart, scope='scheduled') {
  const start = weekOf(today,weekStart), current = targetAt(h,start);
  demand(['current','next','scheduled'].includes(scope));
  if(scope==='current') {
    // After changing the week start, the initial dated target may sit inside
    // this week rather than on its boundary. Keep the initial anchor intact.
    const from=start<h.targets[0].from?h.targets[0].from:start;
    return {current,from,effective:start,target:current,pending:false};
  }
  // Re-grouping a week cannot turn an already reached calendar date
  // back into an editable future target.
  const cutoff=[today,h.created,h.days.at(-1)??today].sort().at(-1);
  const nextBoundary=addDays(weekOf(cutoff,weekStart),7);
  // Explicit next-week UI always means the immediate next boundary. A
  // scheduled record on a differently grouped date remains intact; an exact
  // boundary override makes the selected goal the one actually displayed.
  if(scope==='next')return {current,from:nextBoundary,effective:nextBoundary,target:targetAt(h,nextBoundary),pending:h.targets.some(t=>t.from===nextBoundary)};
  // Legacy plan is used to describe already scheduled dated records in the
  // summary and preserves their meaning for existing backup/model calls.
  const pending=h.targets.slice(1).find(t=>t.from>cutoff);
  const from=pending?.from??nextBoundary;
  const boundary = weekOf(from,weekStart);
  const effective = boundary===from ? boundary : addDays(boundary,7);
  return {current,from,effective,target:pending?.target ?? targetAt(h,from),pending:!!pending};
}
export function editHabit(state, id, values, today) {
  const next = validate(state), h = next.habits.find(h => h.id === id);
  demand(h && integer(values.target,1,7));
  h.name = values.name.trim(); h.note = values.note.trim();
  const scope=values.targetScope??'scheduled';
  const plan = targetPlan(h,today,next.weekStart,scope);
  // Name/note-only saves must never remove or rewrite scheduled dates.
  if (values.targetChanged===false) return validate(next);
  if (values.targetChanged!==true && values.target===plan.target) return validate(next);
  if (today<h.created || today<(h.days.at(-1)??today))
    throw new Error('Cihaz tarihi kayıtlı tarihlerden önce. Hedef değiştirilmedi.');
  // A form left open across a calendar boundary must not change a different
  // scheduled record than the one the user actually saw.
  if (values.expectedTargetFrom!==undefined && values.expectedTargetFrom!==plan.from)
    throw new Error('Hedefin başlangıç tarihi değişti. Formu kapatıp tekrar aç.');
  if (values.target===plan.target) return validate(next);
  if(scope==='current') {
    // Change only the target at the selected current week boundary. Any
    // earlier dated records and all later dated targets stay untouched.
    if(plan.from>today || plan.from<h.targets[0].from)
      throw new Error('Cihaz tarihi alışkanlığın başlangıç tarihinden önce. Hedef değiştirilmedi.');
    if(plan.from===h.targets[0].from) h.targets[0].target=values.target;
    else {
      const previous=h.targets.filter(t=>t.from<plan.from).at(-1).target;
      h.targets=h.targets.filter(t=>t.from!==plan.from);
      if(values.target!==previous)h.targets.push({from:plan.from,target:values.target});
      h.targets.sort((a,b)=>a.from.localeCompare(b.from));
    }
    return validate(next);
  }
  // A clock rollback must never permit replacing the original target or
  // inserting a record before the habit was created. Reached dates remain
  // immutable; a cancellation compares to the prior dated target, not a
  // regrouped week's displayed target.
  if (plan.from<=today || plan.from<=h.targets[0].from)
    throw new Error('Cihaz tarihi alışkanlığın başlangıç tarihinden önce. Hedef değiştirilmedi.');
  const previous=h.targets.filter(t=>t.from<plan.from).at(-1).target;
  // Only replace or cancel the specific upcoming record. Later records may
  // come from a backup created in another time zone and must be preserved.
  h.targets = h.targets.filter(t => t.from!==plan.from);
  if (values.target!==previous) h.targets.push({from:plan.from,target:values.target});
  h.targets.sort((a,b)=>a.from.localeCompare(b.from));
  return validate(next);
}
export function toggleDay(state, id, day, today) {
  const next = validate(state), h = next.habits.find(h => h.id === id);
  demand(h && !h.archived && isDateKey(day) && day >= h.targets[0].from && day <= today);
  const days = new Set(h.days);
  if (days.has(day)) days.delete(day); else days.add(day);
  h.days = Array.from(days).sort();
  return validate(next);
}
// Apply absolute widget marks (not relative toggles), so replay after a process
// interruption cannot double-toggle a persisted day. Validate the actual model.
export function applyWidgetMarks(state,changes) {
  const next=validate(state);
  demand(Array.isArray(changes)&&changes.length<=3500);
  const habits=new Map(next.habits.map(h=>[h.id,h])), touched=new Map();
  for(const mark of changes){
    demand(exact(mark,['id','day','marked','observed']) &&
      typeof mark.id==='string' && typeof mark.marked==='boolean' &&
      isDateKey(mark.day)&&isDateKey(mark.observed)&&mark.day<=mark.observed);
    const h=habits.get(mark.id);
    demand(h&&!h.archived&&mark.day>=h.targets[0].from);
    let days=touched.get(h.id);
    if(!days){days=new Set(h.days);touched.set(h.id,days);}
    if(mark.marked)days.add(mark.day);else days.delete(mark.day);
  }
  for(const [id,days] of touched)habits.get(id).days=Array.from(days).sort();
  return validate(next);
}
// Store a calendar anchor at the middle of the paused week; regrouping
// preserves dates and associates the pause with the majority of its original days.
export function setWeekPaused(state,id,today,paused,expectedStart) {
  const next=validate(state),h=next.habits.find(h=>h.id===id);
  demand(h&&!h.archived&&typeof paused==='boolean'&&isDateKey(today)&&today>=h.created&&today>=(h.days.at(-1)??today));
  const start=weekOf(today,next.weekStart);
  demand(expectedStart===undefined||expectedStart===start);
  if(paused===pausedAt(h,start))return next;
  if(paused)h.pauses.push(addDays(start,3));
  else h.pauses=h.pauses.filter(d=>d<start||d>addDays(start,6));
  h.pauses.sort();return validate(next);
}
export function archiveHabit(state,id,archived) {
  const next = validate(state), h = next.habits.find(h => h.id === id);
  demand(h && typeof archived === 'boolean'); h.archived = archived;
  return validate(next);
}
export function changeWeekStart(state,start,allowRegroup=false) {
  // Changing the week start after tracking deliberately recalculates buckets,
  // but only after explicit confirmation. Calendar dates are never changed.
  demand([0,1].includes(start) && (allowRegroup || state.habits.every(h => h.days.length === 0 && h.targets.length === 1 && !(h.pauses??[]).length)));
  return validate({...state,weekStart:start});
}

// Android widget projection. Never contains notes or historical records.
// The app's authoritative local state and existing calendar model remain unchanged.
export function widgetProjection(state,today,offset,dark,valid=true) {
  const start=weekOf(today,state.weekStart),dates=weekDates(start),last=dates.at(-1);
  return {date:today,offset,dark,valid,weekStart:state.weekStart,todayIndex:dates.indexOf(today),
    habits:valid?state.habits.filter(h=>!h.archived && h.targets[0].from<=last && (h.created<=today||h.days.some(d=>d<=today))).map(h=>{
      const p=weekProgress(h,start,today);
      const done=new Set(h.days);
      return {id:h.id,name:h.name,count:p.count,target:p.target,paused:!!p.paused,
        marks:dates.map(d=>d>today?'-':done.has(d)?'1':'0').join(''),
        editable:dates.map(d=>d<=today&&d>=h.targets[0].from?'1':'0').join('')};
    }):[]};
}

// Minimal forward projection basis for native widgets. No notes, archived habits,
// or historical marks before the previous week are copied. Pending widget marks
// remain in the native journal and are overlaid separately by absolute date.
export function widgetRolloverPlan(state,today) {
  const origin=addDays(weekOf(today,state.weekStart),-7);
  return {origin,habits:state.habits.filter(h=>!h.archived).map(h=>({
    id:h.id,name:h.name,created:h.created,firstMark:h.days[0]??'',
    targets:h.targets.map(t=>({from:t.from,target:t.target})),
    days:h.days.filter(d=>d>=origin),
    pauses:(h.pauses??[]).filter(d=>d>=origin)
  }))};
}

// Read-only calendar projections use the same dated target records as the
// weekly view. A day without a mark is neutral, not a failed daily target.
function historyDate(day) {
  const d=new Date(day+'T00:00:00Z');
  if(typeof day!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(day)||!Number.isFinite(d.getTime())||d.toISOString().slice(0,10)!==day)throw new Error('Tarih geçersiz.');
  return d;
}
function historyAdd(day,n){return new Date(historyDate(day).getTime()+n*DAY).toISOString().slice(0,10);}
function historyWeek(day,start){return historyAdd(day,-((historyDate(day).getUTCDay()-start+7)%7));}
export function periodOf(day,mode) {
  historyDate(day);
  if(mode==='month')return day.slice(0,7)+'-01';
  if(mode==='year')return day.slice(0,4)+'-01-01';
  throw new Error('Görünüm geçersiz.');
}
export function stepPeriod(start,mode,n) {
  const d=historyDate(periodOf(start,mode));
  if(mode==='month')d.setUTCMonth(d.getUTCMonth()+n);
  else d.setUTCFullYear(d.getUTCFullYear()+n);
  return d.toISOString().slice(0,10);
}
export function earliestHistoryPeriod(state,today,mode) {
  const dates=[today];
  for(const h of state.habits){
    if(h.created<=today)dates.push(h.targets[0].from);
    if(h.days[0] && h.days[0]<=today)dates.push(h.days[0]);
  }
  return periodOf(dates.sort()[0],mode);
}
export function monthHistory(h,month,today,weekStart) {
  const start=periodOf(month,'month'),end=historyAdd(stepPeriod(start,'month',1),-1);
  const first=historyWeek(start,weekStart),last=historyAdd(historyWeek(end,weekStart),6),done=new Set(h.days);
  const cells=[];let marked=0;
  for(let day=first;day<=last;day=historyAdd(day,1)){
    if(day<start||day>end){cells.push({day:null,status:'blank'});continue;}
    let status=day>today?'future':done.has(day)?'done':day<h.targets[0].from||h.archived?'untracked':'open';
    if(status==='done')marked++;
    cells.push({day,status});
  }
  const weeks=[];
  for(let week=first;week<=last;week=historyAdd(week,7))weeks.push(historyWeekProgress(h,week,today,done));
  const visible=start<=today&&(h.archived?marked>0||weeks.some(w=>w.status==='paused'):h.targets[0].from<=end&&h.created<=today||marked>0);
  return {start,end,marked,cells,weeks,visible};
}
function historyWeekProgress(h,week,today,done) {
  const last=historyAdd(week,6),target=targetAt(h,week);
  const count=Array.from({length:7},(_,i)=>historyAdd(week,i)).filter(d=>d<=today&&done.has(d)).length;
  let status;
  if(week>today)status='future';
  else if(pausedAt(h,week))status='paused';
  else if((last<h.targets[0].from||h.archived)&&count===0)status='untracked';
  else if(count>=target)status='goal';
  else if(h.archived)status='recorded';
  else if(last>=today)status='current';
  else status='partial';
  return {week,last,count,target,status};
}
export function annualHistory(h,year,today,weekStart) {
  const start=periodOf(year,'year'),end=historyAdd(stepPeriod(start,'year',1),-1);
  let first=historyWeek(start,weekStart);
  // A spanning week belongs to its start year, never counted twice.
  if(first<start)first=historyAdd(first,7);
  const done=new Set(h.days),weeks=[];let successful=0,closedSuccessful=0,closedTracked=0,current=null;
  for(let week=first;week<=end;week=historyAdd(week,7)){
    const w=historyWeekProgress(h,week,today,done);
    if(w.status==='goal')successful++;
    if(!h.archived && w.last<today && (w.status==='goal'||w.status==='partial')){
      closedTracked++;if(w.status==='goal')closedSuccessful++;
    }
    if(w.week<=today&&w.last>=today&&w.status!=='untracked')current=w;
    weeks.push(w);
  }
  const marked=h.days.filter(d=>d>=start&&d<=end&&d<=today).length;
  const visible=start<=today&&(h.archived?marked>0||weeks.some(w=>w.count>0||w.status==='paused'):h.targets[0].from<=end&&h.created<=today||marked>0);
  return {start,end,successful,closedSuccessful,closedTracked,current,marked,weeks,visible};
}
