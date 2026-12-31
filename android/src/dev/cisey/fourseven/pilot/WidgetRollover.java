package dev.cisey.fourseven.pilot;

import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TimeZone;

/** Read-only calendar projection. The JavaScript model remains authoritative. */
final class WidgetRollover {
    private static final TimeZone UTC=TimeZone.getTimeZone("UTC");
    static final int MAX_PLAN=2_000_000;
    private static SimpleDateFormat format(){
        SimpleDateFormat f=new SimpleDateFormat("yyyy-MM-dd",Locale.US);
        f.setTimeZone(UTC);f.setLenient(false);return f;
    }
    private static Calendar day(String value)throws Exception {
        SimpleDateFormat f=format();
        if(!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")||!f.format(f.parse(value)).equals(value))
            throw new IllegalArgumentException("date");
        Calendar c=Calendar.getInstance(UTC,Locale.US);c.setTime(f.parse(value));return c;
    }
    private static String add(String value,int count)throws Exception {
        Calendar c=day(value);c.add(Calendar.DATE,count);return format().format(c.getTime());
    }
    private static int index(String date,int weekStart)throws Exception {
        return (day(date).get(Calendar.DAY_OF_WEEK)-1-weekStart+7)%7;
    }
    private static Set<String> dates(JSONArray arr)throws Exception {
        Set<String> out=new HashSet<>();
        for(int i=0;i<arr.length();i++) {
            String k=arr.getString(i);day(k);if(!out.add(k))throw new IllegalArgumentException("duplicate date");
        }
        return out;
    }
    static String project(String planRaw,WidgetStore.Snapshot base,String date,int offset,JSONArray changes)throws Exception {
        if(planRaw==null||planRaw.isEmpty()||planRaw.length()>MAX_PLAN||!base.valid
            ||offset< -840||offset>840)throw new IllegalArgumentException("plan");
        JSONObject plan=new JSONObject(planRaw);
        String origin=plan.getString("origin");day(origin);
        int todayIndex=index(date,base.weekStart);
        String start=add(date,-todayIndex),last=add(start,6);
        if(start.compareTo(origin)<0)throw new IllegalArgumentException("date before projection");
        JSONArray input=plan.getJSONArray("habits"),out=new JSONArray();
        if(input.length()>500||changes.length()>3500)throw new IllegalArgumentException("limit");
        Set<String> ids=new HashSet<>();Map<String,Map<String,Boolean>> overrides=new HashMap<>();
        for(int i=0;i<changes.length();i++) {
            JSONObject change=changes.getJSONObject(i);
            String id=change.getString("id"),key=change.getString("day"),observed=change.getString("observed");
            day(key);day(observed);if(key.compareTo(observed)>0)throw new IllegalArgumentException("future mark");
            Object marked=change.get("marked");if(!(marked instanceof Boolean))throw new IllegalArgumentException("mark");
            overrides.computeIfAbsent(id,k->new HashMap<>()).put(key,(Boolean)marked);
        }
        String[] week=new String[7];for(int i=0;i<7;i++)week[i]=add(start,i);
        for(int i=0;i<input.length();i++) {
            JSONObject h=input.getJSONObject(i);
            String id=h.getString("id"),name=h.getString("name"),created=h.getString("created"),firstMark=h.getString("firstMark");
            if(!id.matches("[A-Za-z0-9_-]{1,80}")||!ids.add(id)||name.isEmpty()||name.length()>80)
                throw new IllegalArgumentException("habit");
            day(created);if(!firstMark.isEmpty())day(firstMark);
            JSONArray targets=h.getJSONArray("targets");
            if(targets.length()==0||targets.length()>6000)throw new IllegalArgumentException("targets");
            String first=targets.getJSONObject(0).getString("from"),previous="";
            int target=targets.getJSONObject(0).getInt("target");
            for(int j=0;j<targets.length();j++) {
                JSONObject t=targets.getJSONObject(j);String from=t.getString("from");day(from);int value=t.getInt("target");
                if(from.compareTo(previous)<=0||value<1||value>7)throw new IllegalArgumentException("target");
                if(from.compareTo(start)<=0)target=value;previous=from;
            }
            Set<String> done=dates(h.getJSONArray("days")),pauses=dates(h.getJSONArray("pauses"));
            Map<String,Boolean> changed=overrides.remove(id);
            if(changed!=null)for(Map.Entry<String,Boolean> m:changed.entrySet()){
                String k=m.getKey();if(k.compareTo(first)<0)throw new IllegalArgumentException("pre-tracking mark");
                if(m.getValue())done.add(k);
                else done.remove(k);
            }
            // A pending removal may remove the first saved mark. Preserve only
            // the earlier history fact outside our projection window.
            if(firstMark.isEmpty()||firstMark.compareTo(origin)>=0)firstMark="";
            for(String k:done)if(firstMark.isEmpty()||k.compareTo(firstMark)<0)firstMark=k;
            if(first.compareTo(last)>0||(created.compareTo(date)>0&&(firstMark.isEmpty()||firstMark.compareTo(date)>0)))continue;
            StringBuilder marks=new StringBuilder(),editable=new StringBuilder();int count=0;boolean paused=false;
            for(int j=0;j<7;j++) {
                String k=week[j];boolean past=j<=todayIndex,marked=past&&done.contains(k);
                marks.append(past?(marked?'1':'0'):'-');
                editable.append(past&&k.compareTo(first)>=0?'1':'0');
                if(marked)count++;if(pauses.contains(k))paused=true;
            }
            out.put(new JSONObject().put("id",id).put("name",name).put("marks",marks.toString())
                .put("editable",editable.toString()).put("count",count).put("target",target).put("paused",paused));
        }
        if(!overrides.isEmpty())throw new IllegalArgumentException("unknown habit");
        return new JSONObject().put("date",date).put("offset",offset).put("weekStart",base.weekStart)
            .put("todayIndex",todayIndex).put("dark",base.dark).put("valid",true).put("habits",out).toString();
    }
    static boolean same(WidgetStore.Snapshot a,WidgetStore.Snapshot b) {
        if(!a.date.equals(b.date)||a.offset!=b.offset||a.weekStart!=b.weekStart||a.todayIndex!=b.todayIndex
            ||a.dark!=b.dark||a.valid!=b.valid||a.habits.size()!=b.habits.size())return false;
        for(int i=0;i<a.habits.size();i++) {
            WidgetStore.Habit x=a.habits.get(i),y=b.habits.get(i);
            if(!x.id.equals(y.id)||!x.name.equals(y.name)||!x.marks.equals(y.marks)||!x.editable.equals(y.editable)
                ||x.count!=y.count||x.target!=y.target||x.paused!=y.paused)return false;
        }
        return true;
    }
}
