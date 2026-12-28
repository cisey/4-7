import test from 'node:test';
import assert from 'node:assert/strict';
import * as m from '../model.mjs';
const today='2026-12-30', id='sample';
const sample=(target=4)=>m.addHabit(m.fresh(),{name:'Okuma',note:'15 dakika',target},today,id);
const h=s=>s.habits[0];
test('local calendar day never derived from UTC timestamp',()=>{
  const local=new Date(2026,11,28,0,1);
  assert.equal(m.dateKey(local),'2026-12-28');
});
test('Monday / Sunday week start, year and leap day boundaries',()=>{
  assert.equal(m.weekOf('2027-01-01',1),'2026-12-28');
  assert.equal(m.weekOf('2027-01-01',0),'2026-12-27');
  assert.equal(m.weekOf('2028-02-29',1),'2028-02-28');
  assert.equal(m.addDays('2028-02-28',1),'2028-02-29');
  assert.equal(m.addDays('2028-02-29',1),'2028-03-01');
  assert.equal(m.addDays('2026-12-31',1),'2027-01-01');
  assert.equal(m.isDateKey('2027-02-29'),false);
});
test('DST arithmetic uses calendar dates, not elapsed local hours',()=>{
  assert.deepEqual(m.weekDates('2027-03-08'),['2027-03-08','2027-03-09','2027-03-10','2027-03-11','2027-03-12','2027-03-13','2027-03-14']);
  assert.equal(m.addDays('2027-11-07',1),'2027-11-08');
});
test('default target and progress 0, 3, 4, 7 distinct days',()=>{
  let s=sample(), start='2026-12-28', sunday='2027-01-03';
  assert.deepEqual(m.weekProgress(h(s),start),{count:0,target:4,remaining:4,achieved:false});
  for(const d of m.weekDates(start).slice(0,3))s=m.toggleDay(s,id,d,sunday);
  assert.deepEqual(m.weekProgress(h(s),start),{count:3,target:4,remaining:1,achieved:false});
  s=m.toggleDay(s,id,'2026-12-31',sunday);
  assert.deepEqual(m.weekProgress(h(s),start),{count:4,target:4,remaining:0,achieved:true});
  for(const d of m.weekDates(start).slice(4))s=m.toggleDay(s,id,d,sunday);
  assert.equal(m.countWeek(h(s),start),7);
  s=m.toggleDay(s,id,'2026-12-28',sunday);assert.equal(m.countWeek(h(s),start),6);
  s=m.toggleDay(s,id,'2026-12-28',sunday);assert.equal(m.countWeek(h(s),start),7);
});
test('target 1 and 7 accepted, outside range rejected',()=>{
  assert.equal(m.targetAt(h(sample(1)),m.weekOf(today)),1);
  assert.equal(m.targetAt(h(sample(7)),m.weekOf(today)),7);
  assert.throws(()=>sample(0));assert.throws(()=>sample(8));assert.throws(()=>sample(1.5));
});
test('earlier days in joining week usable; future and preceding week not',()=>{
  const s=sample();
  assert.equal(m.toggleDay(s,id,'2026-12-28',today).habits[0].days.length,1);
  assert.throws(()=>m.toggleDay(s,id,'2026-12-27',today));
  assert.throws(()=>m.toggleDay(s,id,'2026-12-31',today));
});
test('changing target takes effect next week, keeps prior achievement',()=>{
  let s=sample(3);
  for(const d of ['2026-12-28','2026-12-29','2026-12-30'])s=m.toggleDay(s,id,d,today);
  s=m.editHabit(s,id,{name:'Kitap',note:'',target:5},today);
  assert.equal(h(s).name,'Kitap');
  assert.equal(m.weekProgress(h(s),'2026-12-28').achieved,true);
  assert.equal(m.targetAt(h(s),'2027-01-04'),5);
  s=m.editHabit(s,id,{name:'Kitap',note:'',target:3},today);
  assert.equal(h(s).targets.length,1);
});
test('week-start history change requires explicit approval and dates intact',()=>{
  const s=m.toggleDay(sample(),id,today,today);
  assert.throws(()=>m.changeWeekStart(s,0));
  const next=m.changeWeekStart(s,0,true);
  assert.deepEqual(h(next).days,h(s).days);assert.equal(next.weekStart,0);
  assert.equal(m.changeWeekStart(sample(),0).weekStart,0);
});
test('closed weeks remain after long gaps; no future completion counted',()=>{
  let s=sample(1);
  s=m.toggleDay(s,id,today,today);
  s=m.toggleDay(s,id,'2027-05-05','2027-05-05');
  assert.equal(m.successfulWeeks(h(s),1,'2027-05-04'),1);
  assert.equal(m.successfulWeeks(h(s),1,'2027-05-06'),2);
  assert.equal(m.weekProgress(h(s),'2027-05-03','2027-05-04').count,0);
});
test('archive reversible and does not destroy dates',()=>{
  const s=m.toggleDay(sample(),id,today,today), archived=m.archiveHabit(s,id,true);
  assert.equal(h(archived).archived,true);assert.deepEqual(h(archived).days,h(s).days);
  assert.throws(()=>m.toggleDay(archived,id,today,today));
  assert.deepEqual(m.archiveHabit(archived,id,false),s);
});
test('backup roundtrip and unknown versions, records or duplicate keys refused',()=>{
  const s=m.toggleDay(sample(),id,today,today);
  assert.deepEqual(m.decode(m.encode(s)),s);
  for(const x of ['','{}','null','[]',JSON.stringify({...s,version:2}),JSON.stringify({...s,habits:[h(s),h(s)]})])assert.throws(()=>m.decode(x));
  assert.throws(()=>m.validate({...s,habits:[{...h(s),days:[today,today]}]}));
  assert.throws(()=>m.validate({...s,habits:[{...h(s),days:['2026-02-30']}]}));
  assert.throws(()=>m.validate({...s,habits:[{...h(s),name:''}]}));
  assert.throws(()=>m.decode(' '.repeat(m.MAX_BACKUP+1)));
});
test('no input mutation',()=>{
  const s=sample(), raw=m.encode(s);m.toggleDay(s,id,today,today);m.archiveHabit(s,id,true);
  assert.equal(m.encode(s),raw);
});

test('oldest supported creation can start in previous year on Sunday',()=>{
  const s=m.addHabit({...m.fresh(),weekStart:0},{name:'Eski',note:'',target:1},'1900-01-01','old');
  assert.equal(h(s).targets[0].from,'1899-12-31');
  assert.equal(m.weekOf(h(s).targets[0].from,1),'1899-12-25');
  assert.equal(m.countWeek(h(s),'1899-12-31'),0);
  assert.deepEqual(m.decode(m.encode(s)),s);
});
test('backup limits count UTF-8 bytes, not JS code units',()=>{
  const s=sample();
  const raw=JSON.stringify(s)+' '.repeat(m.MAX_BACKUP-JSON.stringify(s).length);
  assert.equal(raw.length,m.MAX_BACKUP);
  assert.throws(()=>m.decode(raw.replace('Okuma','漢字仮名文')));
  const tooBig=Array.from({length:500},(_,i)=>({...h(s),id:'habit'+i,name:'界'.repeat(80),note:'界'.repeat(120),days:Array.from({length:270},(_,j)=>m.addDays('2026-12-28',j))}));
  const other={...s,habits:tooBig};
  assert.ok(JSON.stringify(other).length<m.MAX_BACKUP);
  assert.ok(new TextEncoder().encode(JSON.stringify(other)).byteLength>m.MAX_BACKUP);
  assert.throws(()=>m.encode(other));
  const valid={...s,habits:tooBig.slice(0,100)};assert.deepEqual(m.decode(m.encode(valid)),valid);
});
