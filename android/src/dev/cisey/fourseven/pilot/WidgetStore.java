package dev.cisey.fourseven.pilot;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TimeZone;

/** Derived display data only. There is deliberately no habit mutation API. */
final class WidgetStore {
    private static final String PROJECTION="widget_projection", CONFIG="widget_config";
    static final int MAX=200_000;
    static final class Habit {
        final String id,name,marks;final int count,target;final boolean paused;
        Habit(JSONObject value)throws Exception {
            id=value.getString("id");name=value.getString("name");marks=value.getString("marks");
            count=value.getInt("count");target=value.getInt("target");paused=value.optBoolean("paused",false);
            if(!id.matches("[A-Za-z0-9_-]{1,80}")||name.isEmpty()||name.length()>80||
                !marks.matches("[01-]{7}")||count<0||count>7||target<1||target>7||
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
                for(int d=0;d<7;d++)if((d>todayIndex)!=(h.marks.charAt(d)=='-'))throw new IllegalArgumentException();
                habits.add(h);
            }
        }
        List<Habit> pickAll(List<String> selected){
            List<Habit> result=new ArrayList<>();
            if(selected.isEmpty())return new ArrayList<>(habits.subList(0,Math.min(3,habits.size())));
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
    static Snapshot read(Context c){
        try{return new Snapshot(projection(c).getString("snapshot",null));}catch(Exception e){return null;}
    }
    static boolean fresh(Context c,Snapshot s){return s!=null && !projection(c).getBoolean("stale",true) && s.isFresh();}
    static boolean publish(Context c,String raw) {
        try{new Snapshot(raw);}catch(Exception e){return false;}
        return projection(c).edit().putString("snapshot",raw).putBoolean("stale",false).commit();
    }
    static void invalidate(Context c){projection(c).edit().putBoolean("stale",true).commit();}
    static List<String> selected(Context c,int widgetId){
        ArrayList<String> result=new ArrayList<>();
        String raw=config(c).getString("id_"+widgetId,"");
        for(String id:raw.split(","))if(result.size()<3&&id.matches("[A-Za-z0-9_-]{1,80}")&&!result.contains(id))result.add(id);
        return result;
    }
    static boolean coral(Context c,int widgetId){return config(c).getBoolean("coral_"+widgetId,false);}
    static void select(Context c,int widgetId,List<String> ids,boolean coral){
        config(c).edit().putString("id_"+widgetId,android.text.TextUtils.join(",",ids)).putBoolean("coral_"+widgetId,coral).apply();
    }
    static void remove(Context c,int widgetId){config(c).edit().remove("id_"+widgetId).remove("coral_"+widgetId).apply();}
}
