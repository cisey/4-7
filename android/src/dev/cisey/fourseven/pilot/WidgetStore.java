package dev.cisey.fourseven.pilot;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import java.util.Date;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TimeZone;

/** Widget display projection plus a durable, idempotent pending-mark journal. */
final class WidgetStore {
    private static final String PROJECTION="widget_projection", CONFIG="widget_config";
    static final int MAX=200_000;
    static final class Habit {
        final String id,name,marks,editable;final int count,target;final boolean paused;
        Habit(JSONObject value)throws Exception {
            id=value.getString("id");name=value.getString("name");marks=value.getString("marks");
            editable=value.optString("editable","0000000");
            count=value.getInt("count");target=value.getInt("target");paused=value.optBoolean("paused",false);
            if(!id.matches("[A-Za-z0-9_-]{1,80}")||name.isEmpty()||name.length()>80||
                !marks.matches("[01-]{7}")||!editable.matches("[01]{7}")||count<0||count>7||target<1||target>7||
                marks.chars().filter(ch->ch=='1').count()!=count)throw new IllegalArgumentException();
        }
    }
    static final class Snapshot {
        final String date;final int offset,weekStart,todayIndex;final boolean dark,valid;
        final List<Habit> habits=new ArrayList<>();
        Snapshot(String raw)throws Exception {
            if(raw==null||raw.isEmpty()||raw.length()>MAX)throw new IllegalArgumentException();
            JSONObject obj=new JSONObject(raw);
            date=obj.getString("date");offset=obj.getInt("offset");weekStart=obj.getInt("weekStart");
            todayIndex=obj.getInt("todayIndex");dark=obj.getBoolean("dark");valid=obj.getBoolean("valid");
            JSONArray arr=obj.getJSONArray("habits");
            if(!date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")||offset< -840||offset>840||
                (weekStart!=0&&weekStart!=1)||todayIndex<0||todayIndex>6||arr.length()>500||(!valid&&arr.length()!=0))throw new IllegalArgumentException();
            Set<String> ids=new HashSet<>();
            for(int i=0;i<arr.length();i++){
                Habit h=new Habit(arr.getJSONObject(i));
                if(!ids.add(h.id))throw new IllegalArgumentException();
                for(int d=0;d<7;d++)if((d>todayIndex)!=(h.marks.charAt(d)=='-') || (d>todayIndex&&h.editable.charAt(d)=='1'))throw new IllegalArgumentException();
                habits.add(h);
            }
        }
        List<Habit> pickAll(List<String> selected){
            List<Habit> result=new ArrayList<>();
            if(selected.isEmpty())return new ArrayList<>(habits);
            for(String id:selected)for(Habit h:habits)if(h.id.equals(id)){result.add(h);break;}
            return result;
        }
        boolean isFresh() {
            Date now=new Date();
            String day=new SimpleDateFormat("yyyy-MM-dd",Locale.US).format(now);
            int tzOffset= -TimeZone.getDefault().getOffset(now.getTime())/60000;
            return valid && day.equals(date) && offset==tzOffset;
        }
    }
    private static SharedPreferences projection(Context c){return c.getSharedPreferences(PROJECTION,Context.MODE_PRIVATE);}
    private static SharedPreferences config(Context c){return c.getSharedPreferences(CONFIG,Context.MODE_PRIVATE);}
    static synchronized Snapshot read(Context c){
        try {
            SharedPreferences prefs=projection(c);
            Snapshot saved=new Snapshot(prefs.getString("snapshot",null));
            if(!saved.valid||prefs.getBoolean("stale",true)||saved.isFresh())return saved;
            Date now=new Date();
            String today=new SimpleDateFormat("yyyy-MM-dd",Locale.US).format(now);
            int offset=-TimeZone.getDefault().getOffset(now.getTime())/60000;
            // Recompute solely from the last authoritative plan plus the durable
            // journal; never unlock an interrupted app transaction.
            String raw=WidgetRollover.project(prefs.getString("rollover",null),saved,today,offset,pending(c));
            Snapshot current=new Snapshot(raw);
            return prefs.edit().putString("snapshot",raw).commit()?current:saved;
        }catch(Exception e){
            try{return new Snapshot(projection(c).getString("snapshot",null));}catch(Exception ignored){return null;}
        }
    }
    static boolean fresh(Context c,Snapshot s){return s!=null && !projection(c).getBoolean("stale",true) && s.isFresh();}
    private static JSONArray pending(Context c)throws Exception {
        JSONArray changes=new JSONArray(projection(c).getString("pendingMarks","[]"));
        if(changes.length()>3500)throw new IllegalStateException("pending mark limit");
        return changes;
    }
    // Publishing a stale JS view must never erase a mark made by a widget.
    static synchronized boolean publish(Context c,String raw) {
        try{
            if(raw==null||raw.length()>MAX+WidgetRollover.MAX_PLAN||pending(c).length()!=0)return false;
            JSONObject payload=new JSONObject(raw);
            JSONObject plan=payload.optJSONObject("rollover");payload.remove("rollover");
            String snapshotRaw=payload.toString();Snapshot snapshot=new Snapshot(snapshotRaw);
            SharedPreferences.Editor editor=projection(c).edit().putString("snapshot",snapshotRaw).putBoolean("stale",false);
            if(snapshot.valid&&plan!=null){
                try {
                    String planRaw=plan.toString();
                    Snapshot check=new Snapshot(WidgetRollover.project(planRaw,snapshot,snapshot.date,snapshot.offset,new JSONArray()));
                    if(!WidgetRollover.same(snapshot,check))throw new IllegalArgumentException("projection mismatch");
                    editor.putString("rollover",planRaw);
                } catch(Exception e) {
                    // Still publish valid current-day rows; never retain an old
                    // plan after any authoritative write.
                    editor.remove("rollover");
                    android.util.Log.w("FourSevenWidget","Forward projection unavailable");
                }
            }else editor.remove("rollover");
            return editor.commit();
        }catch(Exception e){return false;}
    }
    static synchronized void invalidate(Context c){projection(c).edit().putBoolean("stale",true).commit();}
    // Atomically disable widget writes before an authoritative app write/replay.
    // An interrupted replay leaves the journal intact; absolute marks are idempotent.
    static synchronized String beginSync(Context c) {
        try {
            JSONArray changes=pending(c);
            if(!projection(c).edit().putBoolean("stale",true).commit())return "";
            return new JSONObject().put("revision",Long.toString(projection(c).getLong("markRevision",0)))
                .put("changes",changes).toString();
        } catch(Exception e){return "";}
    }
    static synchronized boolean acknowledge(Context c,String revision) {
        if(!projection(c).getBoolean("stale",true) ||
            !Long.toString(projection(c).getLong("markRevision",0)).equals(revision))return false;
        return projection(c).edit().putString("pendingMarks","[]").commit();
    }
    private static String dayKey(String date,int todayIndex,int index)throws Exception {
        SimpleDateFormat fmt=new SimpleDateFormat("yyyy-MM-dd",Locale.US);
        fmt.setTimeZone(TimeZone.getTimeZone("UTC"));fmt.setLenient(false);
        Calendar day=Calendar.getInstance(TimeZone.getTimeZone("UTC"),Locale.US);
        day.setTime(fmt.parse(date));day.add(Calendar.DATE,index-todayIndex);
        return fmt.format(day.getTime());
    }
    // Non-exported receiver passes an immutable intent tied to this view's date
    // and week. Selection, validity, offset and the actual live marks are checked
    // again so old views cannot alter future/untracked days or another habit.
    static synchronized boolean toggle(Context c,AppWidgetManager mgr,int widgetId,String id,int index,
                                       String date,int weekStart,int offset) {
        try {
            AppWidgetProviderInfo info=mgr.getAppWidgetInfo(widgetId);
            if(info==null||!new ComponentName(c,HabitWidget.class).equals(info.provider))return false;
            Snapshot s=read(c);
            if(!fresh(c,s)||!s.date.equals(date)||s.weekStart!=weekStart||s.offset!=offset||
                index<0||index>s.todayIndex)return false;
            Habit selectedHabit=null;
            for(Habit h:s.pickAll(selected(c,widgetId)))if(h.id.equals(id)){selectedHabit=h;break;}
            if(selectedHabit==null||selectedHabit.editable.charAt(index)!='1')return false;
            boolean marked=selectedHabit.marks.charAt(index)!='1';
            String key=dayKey(s.date,s.todayIndex,index);
            JSONObject raw=new JSONObject(projection(c).getString("snapshot",""));
            JSONArray habits=raw.getJSONArray("habits");
            for(int j=0;j<habits.length();j++) {
                JSONObject h=habits.getJSONObject(j);
                if(!h.getString("id").equals(id))continue;
                StringBuilder marks=new StringBuilder(selectedHabit.marks);
                marks.setCharAt(index,marked?'1':'0');
                h.put("marks",marks.toString()).put("count",selectedHabit.count+(marked?1:-1));break;
            }
            JSONArray changes=pending(c),next=new JSONArray();
            for(int j=0;j<changes.length();j++) {
                JSONObject mark=changes.getJSONObject(j);
                if(!(mark.getString("id").equals(id)&&mark.getString("day").equals(key)))next.put(mark);
            }
            if(next.length()>=3500)return false;
            next.put(new JSONObject().put("id",id).put("day",key).put("marked",marked).put("observed",date));
            String projectionJson=raw.toString();new Snapshot(projectionJson);
            return projection(c).edit().putString("snapshot",projectionJson)
                .putString("pendingMarks",next.toString())
                .putLong("markRevision",projection(c).getLong("markRevision",0)+1).commit();
        } catch(Exception e){return false;}
    }
    static List<String> selected(Context c,int widgetId){
        ArrayList<String> result=new ArrayList<>();
        String raw=config(c).getString("id_"+widgetId,"");
        for(String id:raw.split(","))if(result.size()<500&&id.matches("[A-Za-z0-9_-]{1,80}")&&!result.contains(id))result.add(id);
        return result;
    }
    /** Old coral=true widgets migrate on read; absent/false flags follow the app theme.
     * Config keys are scoped to each widget and committed together, never to projection.
     */
    static String theme(Context c,int widgetId){
        SharedPreferences prefs=config(c);
        String raw=prefs.getString("theme_"+widgetId,null);
        return WidgetPalette.valid(raw)?raw:prefs.getBoolean("coral_"+widgetId,false)?"coral":"auto";
    }
    static int opacity(Context c,int widgetId){return WidgetPalette.opacity(config(c).getInt("opacity_"+widgetId,100));}
    static synchronized boolean select(Context c,int widgetId,List<String> ids,String theme,int opacity){
        // WebView bridge writes/replay run off the UI thread; validate and commit
        // under the same monitor as publish/beginSync/invalidate/toggle.
        if(ids==null||!WidgetPalette.valid(theme)||WidgetPalette.opacity(opacity)!=opacity)return false;
        AppWidgetProviderInfo info=AppWidgetManager.getInstance(c).getAppWidgetInfo(widgetId);
        if(info==null||!new ComponentName(c,HabitWidget.class).equals(info.provider))return false;
        Snapshot current=read(c);
        if(!fresh(c,current)||new HashSet<>(ids).size()!=ids.size()||
            (!ids.isEmpty()&&current.pickAll(ids).size()!=ids.size()))return false;
        return config(c).edit().putString("id_"+widgetId,android.text.TextUtils.join(",",ids))
            .putString("theme_"+widgetId,theme).putInt("opacity_"+widgetId,opacity)
            .remove("coral_"+widgetId).commit();
    }
    static synchronized void remove(Context c,int widgetId){
        config(c).edit().remove("id_"+widgetId).remove("coral_"+widgetId)
            .remove("theme_"+widgetId).remove("opacity_"+widgetId).apply();
    }
}
