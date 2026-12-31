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
  for(const x of ['','{}','null','[]',JSON.stringify({...s,version:3}),JSON.stringify({...s,habits:[h(s),h(s)]})])assert.throws(()=>m.decode(x));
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

test('Monday to Sunday preserves pending date, shows effective boundary and note-only saves',()=>{
  const day='2026-12-23', initial=m.addHabit(m.fresh(),{name:'Okuma',note:'',target:4},day,id);
  const pending=m.editHabit(initial,id,{name:'Okuma',note:'',target:6},day);
  const changed=m.changeWeekStart(pending,0,true);
  assert.deepEqual(h(changed).targets,h(pending).targets);
  for(const localDay of [day,'2026-12-27']){
    const plan=m.targetPlan(h(changed),localDay,0);
    assert.deepEqual(plan,{current:4,from:'2026-12-28',effective:'2027-01-03',target:6,pending:true});
    assert.deepEqual(h(m.editHabit(changed,id,{name:'Okuma',note:'not',target:plan.target,targetChanged:false},localDay)).targets,h(pending).targets);
  }
  assert.equal(m.targetAt(h(changed),'2026-12-27'),4);
  assert.equal(m.targetAt(h(changed),'2027-01-03'),6);
});
test('Sunday to Monday can cancel exact off-boundary record, keeping earlier dates',()=>{
  const day='2026-12-23', initial=m.addHabit({...m.fresh(),weekStart:0},{name:'Okuma',note:'',target:4},day,id);
  const pending=m.editHabit(initial,id,{name:'Okuma',note:'',target:6},day);
  const changed=m.changeWeekStart(pending,1,true);
  const plan=m.targetPlan(h(changed),day,1);
  assert.equal(plan.from,'2026-12-27');assert.equal(plan.effective,'2026-12-28');
  const cancelled=m.editHabit(changed,id,{name:'Okuma',note:'',target:4,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(cancelled).targets,h(initial).targets);
  assert.equal(m.targetAt(h(cancelled),'2026-12-28'),4);
});
test('timezone-ahead backup note edit preserves all future records; explicit edit and cancellation target one record',()=>{
  const day='2026-12-27';
  const targets=[{from:'2026-11-30',target:4},{from:'2026-12-28',target:5},{from:'2027-01-04',target:6}];
  const s=m.decode(JSON.stringify({version:1,weekStart:1,habits:[{id,name:'Okuma',note:'',created:'2026-11-30',archived:false,targets,days:[]}]}));
  const plan=m.targetPlan(h(s),day,1);
  assert.equal(plan.target,5);
  assert.deepEqual(h(m.editHabit(s,id,{name:'Okuma',note:'not',target:5,targetChanged:false},day)).targets,targets);
  assert.deepEqual(h(m.editHabit(s,id,{name:'Okuma',note:'not',target:5},day)).targets,targets);
  const updated=m.editHabit(s,id,{name:'Okuma',note:'',target:7,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(updated).targets,[targets[0],{from:'2026-12-28',target:7},targets[2]]);
  const cancelled=m.editHabit(s,id,{name:'Okuma',note:'',target:4,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(cancelled).targets,[targets[0],targets[2]]);
  assert.throws(()=>m.editHabit(s,id,{name:'Okuma',note:'',target:7,targetChanged:true,expectedTargetFrom:plan.from},'2026-12-28'),/başlangıç tarihi/);
  assert.deepEqual(h(m.editHabit(s,id,{name:'Okuma',note:'new',target:5,targetChanged:false,expectedTargetFrom:plan.from},'2026-12-28')).targets,targets);
});

test('elapsed transition cannot become cancellable after Monday-to-Sunday regroup',()=>{
  const created='2026-01-05', elapsed='2026-01-12';
  const values=target=>({name:'Okuma',note:'',target});
  let s=m.addHabit(m.fresh(),values(2),created,id);
  s=m.editHabit(s,id,values(4),created);
  const original=h(s).targets;
  s=m.changeWeekStart(s,0,true);
  const plan=m.targetPlan(h(s),elapsed,0);
  assert.equal(plan.pending,false);
  assert.equal(plan.current,2);
  assert.equal(plan.target,4);
  assert.equal(plan.from,'2026-01-18');
  s=m.editHabit(s,id,{...values(2),targetChanged:true,expectedTargetFrom:plan.from},elapsed);
  assert.deepEqual(h(s).targets,[...original,{from:'2026-01-18',target:2}]);
  s=m.changeWeekStart(s,1,true);
  assert.equal(m.targetAt(h(s),'2026-01-12'),4);
  assert.equal(m.targetAt(h(s),'2026-01-19'),2);
});

test('clock rollback before habit creation preserves initial goal and permits note-only update',()=>{
  const created='2026-01-05', rollback='2026-01-04';
  const s=m.addHabit(m.fresh(),{name:'Okuma',note:'',target:2},created,id);
  const initial=h(s).targets;
  assert.throws(()=>m.editHabit(s,id,{name:'Okuma',note:'',target:5,targetChanged:true},rollback),/tarih/i);
  assert.deepEqual(h(s).targets,initial);
  const edited=m.editHabit(s,id,{name:'Okuma',note:'not',target:2,targetChanged:false},rollback);
  assert.deepEqual(h(edited).targets,initial);assert.equal(h(edited).note,'not');
});
test('after regroup, cancellation compares to prior dated goal, not grouped display',()=>{
  const targets=[{from:'2026-01-05',target:2},{from:'2026-01-12',target:4},{from:'2026-01-19',target:6}];
  const s=m.decode(JSON.stringify({version:1,weekStart:0,habits:[{id,name:'Okuma',note:'',created:'2026-01-05',archived:false,targets,days:[]}]}));
  const day='2026-01-12', plan=m.targetPlan(h(s),day,0);
  assert.equal(plan.current,2);assert.equal(plan.from,'2026-01-19');assert.equal(plan.effective,'2026-01-25');
  const cancelled=m.editHabit(s,id,{name:'Okuma',note:'',target:4,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(cancelled).targets,targets.slice(0,2));
  const replaced=m.editHabit(s,id,{name:'Okuma',note:'',target:2,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(replaced).targets,[...targets.slice(0,2),{from:'2026-01-19',target:2}]);
  assert.throws(()=>m.editHabit(s,id,{name:'Okuma',note:'',target:6,targetChanged:true,expectedTargetFrom:'2026-01-12'},day),/başlangıç tarihi/);
});
test('rollback before a saved completion cannot edit a demonstrably reached target',()=>{
  const s=m.decode(JSON.stringify({version:1,weekStart:1,habits:[{id,name:'Okuma',note:'',created:'2026-01-05',archived:false,targets:[{from:'2026-01-05',target:2},{from:'2026-01-12',target:4}],days:['2026-01-12']}]}));
  const day='2026-01-11',plan=m.targetPlan(h(s),day,1);
  assert.equal(plan.pending,false);assert.equal(plan.from,'2026-01-19');assert.equal(plan.target,4);
  assert.throws(()=>m.editHabit(s,id,{name:'Okuma',note:'',target:5,targetChanged:true,expectedTargetFrom:plan.from},day),/tarih/i);
  assert.deepEqual(h(m.editHabit(s,id,{name:'Okuma',note:'not',target:4,targetChanged:false},day)).targets,h(s).targets);
});
test('multiple dated records in same effective regrouped week are preserved independently',()=>{
  const targets=[{from:'2026-01-05',target:2},{from:'2026-01-12',target:4},{from:'2026-01-13',target:6}];
  const s=m.decode(JSON.stringify({version:1,weekStart:0,habits:[{id,name:'Okuma',note:'',created:'2026-01-05',archived:false,targets,days:[]}]}));
  const day='2026-01-11',plan=m.targetPlan(h(s),day,0);
  assert.equal(plan.from,'2026-01-12');assert.equal(plan.effective,'2026-01-18');assert.equal(plan.target,4);
  assert.equal(m.targetAt(h(s),plan.effective),6);
  const edited=m.editHabit(s,id,{name:'Okuma',note:'',target:5,targetChanged:true,expectedTargetFrom:plan.from},day);
  assert.deepEqual(h(edited).targets,[targets[0],{from:'2026-01-12',target:5},targets[2]]);
  assert.equal(m.targetAt(h(edited),plan.effective),6);
});

test('widget projection follows the single model, date boundary and archived selection',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'private note',target:4},'2026-12-28','widgetA');
  s=m.addHabit(s,{name:'Walk',note:'private',target:2},'2026-12-28','widgetB');
  s=m.toggleDay(s,'widgetA','2026-12-28','2026-12-29');
  s=m.toggleDay(s,'widgetA','2026-12-29','2026-12-29');
  let p=m.widgetProjection(s,'2026-12-28',-180,false);
  assert.deepEqual(p,{date:'2026-12-28',offset:-180,dark:false,valid:true,weekStart:1,todayIndex:0,
    habits:[{id:'widgetA',name:'Read',count:1,target:4,paused:false,marks:'1------',editable:'1000000'},{id:'widgetB',name:'Walk',count:0,target:2,paused:false,marks:'0------',editable:'1000000'}]});
  assert.ok(!JSON.stringify(p).includes('private'));
  p=m.widgetProjection(s,'2026-12-29',-180,true);
  assert.equal(p.habits[0].count,2);assert.equal(p.habits[0].marks,'11-----');
  assert.equal(p.todayIndex,1);assert.equal(p.dark,true);
  p=m.widgetProjection(s,'2027-01-04',0,false);
  assert.equal(p.habits[0].marks,'0------');assert.equal(p.habits[0].count,0);
  s=m.archiveHabit(s,'widgetA',true);
  p=m.widgetProjection(s,'2026-12-29',-180,false);
  assert.deepEqual(p.habits.map(x=>x.id),['widgetB']);
  assert.deepEqual(m.widgetProjection(s,'2026-12-29',-180,false,false).habits,[]);
  const before=m.encode(s);m.widgetProjection(s,'2026-12-29',-180,false);assert.equal(m.encode(s),before);
});

test('monthly history distinguishes actual marks, pre-creation, future and archived uncertainty',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'',target:4},'2026-12-30','cal');
  s=m.toggleDay(s,'cal','2026-12-28','2026-12-30');
  let p=m.monthHistory(h(s),'2026-12-01','2026-12-30',1);
  const stateOf=d=>p.cells.find(c=>c.day===d)?.status;
  assert.equal(stateOf('2026-12-28'),'done');
  assert.equal(stateOf('2026-12-27'),'untracked');
  assert.equal(stateOf('2026-12-29'),'open');
  assert.equal(stateOf('2026-12-30'),'open');
  assert.equal(stateOf('2026-12-31'),'future');assert.equal(p.marked,1);
  assert.equal(p.cells.length%7,0);assert.equal(p.cells[0].day,null);
  p=m.monthHistory(h(m.archiveHabit(s,'cal',true)),'2026-12-01','2026-12-30',0);
  assert.equal(p.cells.find(c=>c.day==='2026-12-30').status,'untracked');
  assert.equal(p.cells.find(c=>c.day==='2026-12-28').status,'done');
  assert.equal(p.visible,true);
  assert.equal(m.monthHistory(h(s),'2026-11-01','2026-12-30',1).visible,false);
  assert.equal(m.earliestHistoryPeriod(s,'2027-02-01','month'),'2026-12-01');
});
test('year weeks are attributed once by start year, actual historical targets preserved',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'',target:2},'2026-12-28','cal');
  for(const day of ['2026-12-28','2027-01-01'])s=m.toggleDay(s,'cal',day,'2027-01-01');
  s=m.editHabit(s,'cal',{name:'Read',note:'',target:4},'2027-01-01');
  const dec=m.annualHistory(h(s),'2026-01-01','2027-01-05',1);
  const jan=m.annualHistory(h(s),'2027-01-01','2027-01-05',1);
  assert.equal(dec.successful,1);assert.equal(dec.marked,1);
  assert.equal(dec.weeks.at(-1).week,'2026-12-28');assert.equal(dec.weeks.at(-1).count,2);
  assert.equal(jan.marked,1);assert.equal(jan.successful,0);
  assert.equal(jan.weeks[0].week,'2027-01-04');assert.equal(jan.weeks[0].target,4);
  assert.equal(jan.weeks[0].status,'current');
  assert.equal(jan.weeks[1].status,'future');
  assert.equal(dec.weeks[0].status,'untracked');
  assert.ok(!jan.weeks.some(w=>dec.weeks.some(x=>x.week===w.week)));
  const archived=m.annualHistory(h(m.archiveHabit(s,'cal',true)),'2027-01-01','2027-02-01',0);
  assert.equal(archived.weeks.find(w=>w.week==='2027-01-10').status,'untracked');
  assert.equal(m.stepPeriod('2026-12-01','month',1),'2027-01-01');
  assert.equal(m.stepPeriod('2027-01-01','month',-1),'2026-12-01');
  assert.equal(m.stepPeriod('2027-01-01','year',-1),'2026-01-01');
  assert.equal(m.monthHistory(h(s),'2028-02-01','2028-02-29',0).cells.filter(c=>c.day).length,29);
});
test('monthly weekly score includes spanning days; annual closed denominator excludes live/future/pre-start',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'',target:2},'2026-12-28','cal');
  s=m.toggleDay(s,'cal','2026-12-28','2027-01-01');
  s=m.toggleDay(s,'cal','2027-01-01','2027-01-01');
  const p=m.monthHistory(h(s),'2027-01-01','2027-01-01',1);
  assert.equal(p.weeks[0].week,'2026-12-28');assert.equal(p.weeks[0].count,2);assert.equal(p.weeks[0].target,2);
  let a=m.annualHistory(h(s),'2026-01-01','2027-01-01',1);
  assert.equal(a.closedTracked,0);assert.equal(a.closedSuccessful,0);assert.equal(a.current.count,2);
  a=m.annualHistory(h(s),'2026-01-01','2027-01-04',1);
  assert.equal(a.closedTracked,1);assert.equal(a.closedSuccessful,1);assert.equal(a.current,null);
  a=m.annualHistory(h(s),'2027-01-01','2027-01-05',1);
  assert.equal(a.closedTracked,0);assert.equal(a.current.week,'2027-01-04');
  const ancient=m.addHabit({...m.fresh(),weekStart:0},{name:'Old',note:'',target:1},'1900-01-01','cal');
  const marked=m.toggleDay(ancient,'cal','1899-12-31','1900-01-01');
  assert.equal(m.earliestHistoryPeriod(marked,'1900-01-01','month'),'1899-12-01');
  assert.equal(m.monthHistory(h(marked),'1899-12-01','1900-01-01',0).marked,1);
  assert.equal(m.annualHistory(h(marked),'1899-01-01','1900-01-01',0).successful,1);
});

test('v1 backup migration preserves all records, v2 requires sorted unique pauses',()=>{
  const old={version:1,weekStart:1,habits:[{id,name:'Okuma',note:'',created:'2026-12-28',archived:false,targets:[{from:'2026-12-28',target:4}],days:['2026-12-28']}]};
  const next=m.decode(JSON.stringify(old));assert.equal(next.version,2);
  assert.deepEqual(next.habits[0],{...old.habits[0],pauses:[]});
  assert.throws(()=>m.validate({...next,habits:[{...next.habits[0],pauses:['2026-12-31','2026-12-31']}]}));
});
test('weekly pause preserves marks and targets, excludes completed target from summary/history and widget',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'',target:1},'2026-12-28',id);
  s=m.toggleDay(s,id,'2026-12-28','2026-12-28');
  const old=s;s=m.setWeekPaused(s,id,'2026-12-28',true,'2026-12-28');
  assert.deepEqual(h(s).pauses,['2026-12-31']);
  assert.deepEqual(h(s).days,h(old).days);assert.deepEqual(h(s).targets,h(old).targets);
  assert.deepEqual(m.weekProgress(h(s),'2026-12-28','2026-12-28'),{count:1,target:1,remaining:0,achieved:false,paused:true});
  assert.equal(m.successfulWeeks(h(s),1,'2027-01-04'),0);
  const annual=m.annualHistory(h(s),'2026-01-01','2027-01-04',1);assert.equal(annual.closedTracked,0);assert.equal(annual.closedSuccessful,0);
  assert.equal(m.monthHistory(h(s),'2026-12-01','2026-12-28',1).weeks.at(-1).status,'paused');
  assert.equal(m.widgetProjection(s,'2026-12-28',-180,false).habits[0].paused,true);
  assert.equal(m.widgetProjection(s,'2027-01-04',-180,false).habits[0].paused,false);
  assert.throws(()=>m.setWeekPaused(s,id,'2027-01-04',false,'2026-12-28'));
  assert.deepEqual(m.setWeekPaused(s,id,'2026-12-28',false,'2026-12-28'),old);
  assert.equal(m.annualHistory(h(old),'2026-01-01','2027-01-04',1).closedTracked,1);
});
test('pause regroup keeps calendar anchors and survives restart without erasing prior pauses',()=>{
  let s=m.addHabit(m.fresh(),{name:'Read',note:'',target:4},'2026-12-28',id);
  s=m.setWeekPaused(s,id,'2026-12-28',true);
  assert.throws(()=>m.changeWeekStart(s,0,false));
  s=m.changeWeekStart(s,0,true);
  assert.equal(m.weekProgress(h(s),'2026-12-27','2026-12-28').paused,true);
  s=m.setWeekPaused(s,id,'2027-01-04',true);
  assert.deepEqual(h(s).pauses,['2026-12-31','2027-01-06']);
  s=m.setWeekPaused(s,id,'2027-01-04',false);
  assert.deepEqual(h(s).pauses,['2026-12-31']);assert.deepEqual(m.decode(m.encode(s)),s);
  assert.throws(()=>m.setWeekPaused(m.archiveHabit(s,id,true),id,'2027-01-04',true));
});

test('future calendar and not-yet-created widget records are neutral',()=>{
  const s=m.addHabit(m.fresh(),{name:'Future',note:'',target:4},'2027-01-01',id);
  assert.equal(m.widgetProjection(s,'2026-12-30',-180,false).habits.length,0);
  assert.equal(m.monthHistory(h(s),'2026-12-01','2026-12-29',1).visible,false);
  assert.equal(m.monthHistory(h(s),'2028-01-01','2027-01-01',1).visible,false);
  const a=m.annualHistory(h(s),'2028-01-01','2027-01-01',1);
  assert.equal(a.visible,false);assert.equal(a.closedTracked,0);assert.equal(a.closedSuccessful,0);
});


test('immediate goal changes only current week, retains previous counts and planned later goals',()=>{
  let state=m.addHabit(m.fresh(),{name:'Arapca',note:'',target:4},'2026-12-21',id);
  for(const d of ['2026-12-21','2026-12-22','2026-12-23','2026-12-24','2026-12-28'])state=m.toggleDay(state,id,d,'2026-12-29');
  state=m.editHabit(state,id,{name:'Arapca',note:'',target:5},'2026-12-29');
  const old=m.encode(state), plan=m.targetPlan(h(state),'2026-12-29',1,'current');
  assert.equal(plan.from,'2026-12-28');assert.equal(plan.target,4);
  let changed=m.editHabit(state,id,{name:'Arapca',note:'',target:6,targetScope:'current',targetChanged:true,expectedTargetFrom:plan.from},'2026-12-29');
  assert.equal(m.encode(state),old);assert.deepEqual(h(changed).days,h(state).days);
  assert.equal(m.weekProgress(h(changed),'2026-12-21').target,4);assert.equal(m.weekProgress(h(changed),'2026-12-21').achieved,true);
  assert.equal(m.weekProgress(h(changed),'2026-12-28').target,6);assert.equal(m.weekProgress(h(changed),'2026-12-28').count,1);
  assert.equal(m.widgetProjection(changed,'2026-12-29',-180,false).habits[0].target,6);
  assert.equal(m.targetAt(h(changed),'2027-01-04'),5);assert.equal(h(changed).targets.length,3);
  changed=m.editHabit(changed,id,{name:'Arapca',note:'',target:4,targetScope:'current'},'2026-12-29');
  assert.deepEqual(h(changed).targets,h(state).targets);
});
test('current goal first week keeps initial date, next scope and rollover guard remain explicit',()=>{
  let state=m.addHabit(m.fresh(),{name:'Read',note:'',target:4},'2026-12-29',id);
  state=m.toggleDay(state,id,'2026-12-28','2026-12-29');
  const before=h(state).targets[0].from;
  state=m.editHabit(state,id,{name:'Read',note:'',target:6,targetScope:'current'},'2026-12-29');
  assert.deepEqual(h(state).targets,[{from:before,target:6}]);assert.equal(m.targetAt(h(state),'2027-01-04'),6);
  const plan=m.targetPlan(h(state),'2026-12-29',1,'current');
  assert.throws(()=>m.editHabit(state,id,{name:'Read',note:'',target:5,targetScope:'current',targetChanged:true,expectedTargetFrom:plan.from},'2027-01-04'),/başlangıç tarihi/);
  const scheduled=m.editHabit(state,id,{name:'Read',note:'',target:5,targetScope:'next'},'2026-12-29');
  assert.equal(m.targetAt(h(scheduled),'2026-12-28'),6);assert.equal(m.targetAt(h(scheduled),'2027-01-04'),5);
  assert.throws(()=>m.editHabit(state,id,{name:'Read',note:'',target:3,targetScope:'current'},'2026-12-28'),/Cihaz tarihi/);
  assert.deepEqual(h(m.editHabit(state,id,{name:'Read',note:'note',target:6,targetScope:'current',targetChanged:false},'2026-12-28')).targets,h(state).targets);
});
test('current scope after week regroup never moves initial date or changes past-week records',()=>{
  let state=m.addHabit(m.fresh(),{name:'Read',note:'',target:4},'2026-12-29',id);
  state=m.changeWeekStart(state,0,true);
  const plan=m.targetPlan(h(state),'2026-12-29',0,'current');
  assert.equal(plan.from,'2026-12-28');assert.equal(plan.effective,'2026-12-27');
  state=m.editHabit(state,id,{name:'Read',note:'',target:6,targetScope:'current'},'2026-12-29');
  assert.deepEqual(h(state).targets,[{from:'2026-12-28',target:6}]);
  state=m.editHabit(state,id,{name:'Read',note:'',target:3,targetScope:'current'},'2027-01-03');
  assert.deepEqual(h(state).targets,[{from:'2026-12-28',target:6},{from:'2027-01-03',target:3}]);
  assert.equal(m.targetAt(h(state),'2026-12-27'),6);assert.equal(m.targetAt(h(state),'2027-01-03'),3);
});


test('next-week scope inserts immediate next boundary and never rewrites distant imported target',()=>{
  const initial=[{from:'2026-12-21',target:4},{from:'2027-01-18',target:7}];
  const state=m.decode(JSON.stringify({version:2,weekStart:1,habits:[{id,name:'Read',note:'',created:'2026-12-21',archived:false,targets:initial,days:['2026-12-21'],pauses:[]}]}));
  const plan=m.targetPlan(h(state),'2026-12-29',1,'next');assert.equal(plan.from,'2027-01-04');assert.equal(plan.target,4);assert.equal(plan.pending,false);
  const edited=m.editHabit(state,id,{name:'Read',note:'',target:5,targetScope:'next',expectedTargetFrom:plan.from},'2026-12-29');
  assert.deepEqual(h(edited).targets,[initial[0],{from:'2027-01-04',target:5},initial[1]]);
  assert.equal(m.targetAt(h(edited),'2026-12-28'),4);assert.equal(m.targetAt(h(edited),'2027-01-04'),5);assert.equal(m.targetAt(h(edited),'2027-01-18'),7);
  assert.deepEqual(h(edited).days,h(state).days);
});


test('explicit next scope overrides regrouped winning target at next boundary without rewriting dated records',()=>{
  const targets=[{from:'2026-01-05',target:2},{from:'2026-01-12',target:4},{from:'2026-01-13',target:6}];
  const state=m.decode(JSON.stringify({version:2,weekStart:0,habits:[{id,name:'Read',note:'',created:'2026-01-05',archived:false,targets,days:[],pauses:[]}]}));
  const plan=m.targetPlan(h(state),'2026-01-11',0,'next');assert.equal(plan.from,'2026-01-18');assert.equal(plan.target,6);
  const edited=m.editHabit(state,id,{name:'Read',note:'',target:5,targetScope:'next',expectedTargetFrom:plan.from},'2026-01-11');
  assert.deepEqual(h(edited).targets,[...targets,{from:'2026-01-18',target:5}]);
  assert.equal(m.targetAt(h(edited),'2026-01-11'),2);assert.equal(m.targetAt(h(edited),'2026-01-18'),5);
});


test('absolute widget journal replay is idempotent and preserves unrelated history',()=>{
  const base=sample(), day='2026-12-28', other='2026-12-29';
  const pre=m.toggleDay(base,id,other,today);
  const changes=[{id,day,marked:true,observed:today}];
  const applied=m.applyWidgetMarks(pre,changes);
  assert.deepEqual(h(applied).days,[day,other]);
  assert.equal(m.encode(m.applyWidgetMarks(applied,changes)),m.encode(applied));
  const removed=m.applyWidgetMarks(applied,[{id,day,marked:false,observed:today}]);
  assert.deepEqual(h(removed).days,[other]);
  assert.throws(()=>m.applyWidgetMarks(base,[{id,day:'2026-12-31',marked:true,observed:today}]));
  assert.throws(()=>m.applyWidgetMarks(base,[{id:'missing',day,marked:true,observed:today}]));
  assert.throws(()=>m.applyWidgetMarks(m.archiveHabit(base,id,true),changes));
  assert.deepEqual(h(base).days,[]);
});

test('widget rollover basis omits notes, archives and old dates while preserving target boundaries',()=>{
  let s=m.fresh();
  s=m.addHabit(s,{name:'Aktif',note:'private note',target:4},'2026-12-10','active');
  s=m.addHabit(s,{name:'Arşiv',note:'private note',target:3},'2026-12-10','archived');
  s=m.archiveHabit(s,'archived',true);
  const h=s.habits[0];
  h.days=['2026-12-10','2026-12-22','2026-12-29'];
  h.pauses=['2026-12-10','2027-01-07'];
  h.targets.push({from:'2027-01-04',target:6});
  const before=m.encode(s),roll=m.widgetRolloverPlan(s,'2026-12-31');
  assert.equal(roll.origin,'2026-12-21');
  assert.equal(roll.habits.length,1);
  assert.equal(roll.habits[0].firstMark,'2026-12-10');
  assert.deepEqual(roll.habits[0].days,['2026-12-22','2026-12-29']);
  assert.deepEqual(roll.habits[0].pauses,['2027-01-07']);
  assert.equal(roll.habits[0].targets.at(-1).target,6);
  assert.ok(!JSON.stringify(roll).includes('private note'));
  assert.equal(m.encode(s),before);
  // Reference projections used to test native date/week rollover semantics.
  const replay=m.applyWidgetMarks(s,[{id:'active',day:'2026-12-31',marked:true,observed:'2026-12-31'}]);
  const same=m.widgetProjection(replay,'2027-01-01',-180,false);
  assert.equal(same.habits[0].count,2);
  assert.equal(same.habits[0].target,4);
  const next=m.widgetProjection(replay,'2027-01-04',-180,false);
  assert.equal(next.habits[0].count,0);
  assert.equal(next.habits[0].target,6);
  assert.equal(next.habits[0].paused,true);
});
