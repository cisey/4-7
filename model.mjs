// Local calendar math uses ISO date keys and UTC arithmetic, never UTC timestamps for "today".
const DAY = 86400000;
export const SCHEMA = 1;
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
  demand(exact(input, ['version','weekStart','habits']) && input.version === SCHEMA &&
    [0,1].includes(input.weekStart) && Array.isArray(input.habits) && input.habits.length <= 500);
  const ids = new Set();
  const habits = input.habits.map(h => {
    demand(exact(h, ['id','name','note','created','archived','targets','days']) &&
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
    return {id:h.id,name:h.name,note:h.note,created:h.created,archived:h.archived,targets,days};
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
export function weekProgress(h, start, today = null) {
  const target = targetAt(h, start), count = countWeek(h, start, today);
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
  for (const [week,count] of counts) if (count>=targetAt(h,week)) successes++;
  return successes;
}
export function addHabit(state, values, today, id) {
  const next = validate(state);
  const name = values.name.trim(), note = values.note.trim();
  demand(!next.habits.some(h => h.id === id) && integer(values.target,1,7) && isDateKey(today));
  next.habits.push({id,name,note,created:today,archived:false,targets:[{from:weekOf(today,next.weekStart),target:values.target}],days:[]});
  return validate(next);
}
// Target records keep their original dates when the calendar grouping changes.
// A dated record first applies to the selected week boundary on or after its date.
export function targetPlan(h, today, weekStart) {
  const start = weekOf(today,weekStart), current = targetAt(h,start);
  // Re-grouping a week cannot turn an already reached calendar date
  // back into an editable future target.
  const cutoff=[today,h.created,h.days.at(-1)??today].sort().at(-1);
  const pending = h.targets.slice(1).find(t=>t.from>cutoff);
  const from = pending?.from ?? addDays(weekOf(cutoff,weekStart),7);
  const boundary = weekOf(from,weekStart);
  const effective = boundary===from ? boundary : addDays(boundary,7);
  return {current,from,effective,target:pending?.target ?? targetAt(h,from),pending:!!pending};
}
export function editHabit(state, id, values, today) {
  const next = validate(state), h = next.habits.find(h => h.id === id);
  demand(h && integer(values.target,1,7));
  h.name = values.name.trim(); h.note = values.note.trim();
  const plan = targetPlan(h,today,next.weekStart);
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
export function archiveHabit(state,id,archived) {
  const next = validate(state), h = next.habits.find(h => h.id === id);
  demand(h && typeof archived === 'boolean'); h.archived = archived;
  return validate(next);
}
export function changeWeekStart(state,start,allowRegroup=false) {
  // Changing the week start after tracking deliberately recalculates buckets,
  // but only after explicit confirmation. Calendar dates are never changed.
  demand([0,1].includes(start) && (allowRegroup || state.habits.every(h => h.days.length === 0 && h.targets.length === 1)));
  return validate({...state,weekStart:start});
}

// Read-only Android widget projection. Never contains notes or writable history.
// The app's authoritative local state and existing calendar model remain unchanged.
export function widgetProjection(state,today,offset,dark,valid=true) {
  const start=weekOf(today,state.weekStart),dates=weekDates(start),last=dates.at(-1);
  return {date:today,offset,dark,valid,weekStart:state.weekStart,todayIndex:dates.indexOf(today),
    habits:valid?state.habits.filter(h=>!h.archived && h.targets[0].from<=last).map(h=>{
      const p=weekProgress(h,start,today);
      const done=new Set(h.days);
      return {id:h.id,name:h.name,count:p.count,target:p.target,
        marks:dates.map(d=>d>today?'-':done.has(d)?'1':'0').join('')};
    }):[]};
}
