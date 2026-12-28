package dev.cisey.fourseven.pilot;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.view.View;
import android.widget.RemoteViews;

public final class HabitWidget extends AppWidgetProvider {
    private static final int[] DAY_IDS={R.id.widget_day0,R.id.widget_day1,R.id.widget_day2,R.id.widget_day3,R.id.widget_day4,R.id.widget_day5,R.id.widget_day6};
    private static final String[] LABELS={"Paz","Pzt","Sal","Çar","Per","Cum","Cmt"};
    static void refreshAll(Context c){
        AppWidgetManager mgr=AppWidgetManager.getInstance(c);
        for(int id:mgr.getAppWidgetIds(new ComponentName(c,HabitWidget.class)))update(c,mgr,id);
    }
    static void update(Context c,AppWidgetManager mgr,int widgetId){
        WidgetStore.Snapshot s=WidgetStore.read(c);
        WidgetStore.Habit h=s==null?null:s.pick(WidgetStore.selected(c,widgetId));
        boolean fresh=WidgetStore.fresh(c,s),dark=s!=null&&s.dark;
        int text=Color.parseColor(dark?"#EDF5F0":"#24302C"), muted=Color.parseColor(dark?"#B8C9BF":"#52635B");
        int accent=Color.parseColor(dark?"#A8E6BC":"#17613F");
        RemoteViews v=new RemoteViews(c.getPackageName(),R.layout.habit_widget);
        v.setInt(R.id.widget_root,"setBackgroundResource",dark?R.drawable.widget_bg_dark:R.drawable.widget_bg_light);
        v.setTextColor(R.id.widget_name,text);v.setTextColor(R.id.widget_status,muted);v.setTextColor(R.id.widget_count,accent);
        boolean visible=fresh&&h!=null;
        v.setTextViewText(R.id.widget_name,h==null?"4/7":h.name);
        v.setViewVisibility(R.id.widget_count,visible?View.VISIBLE:View.GONE);
        v.setViewVisibility(R.id.widget_days,visible?View.VISIBLE:View.GONE);
        if(visible){
            v.setTextViewText(R.id.widget_count,h.count+"/"+h.target);
            for(int i=0;i<7;i++){
                char mark=h.marks.charAt(i);
                String day=LABELS[(s.weekStart+i)%7];
                String symbol=mark=='1'?"✓":mark=='-'?"–":"·";
                v.setTextViewText(DAY_IDS[i],day+"\n"+(i==s.todayIndex&&mark!='1'?"●":symbol));
                v.setTextColor(DAY_IDS[i],mark=='1'||i==s.todayIndex?accent:muted);
                v.setContentDescription(DAY_IDS[i],day+(i==s.todayIndex?", bugün":"")+(mark=='1'?", tamamlandı":mark=='-'?", henüz gelmedi":", işaretlenmedi"));
            }
            v.setTextViewText(R.id.widget_status,"Son görünüm: "+s.date.substring(8,10)+"."+s.date.substring(5,7)+(h.paused?" · Duraklatıldı":" · Aç"));
        }else{
            v.setTextViewText(R.id.widget_status,s==null||!fresh?"Güncel bilgi için aç":"Alışkanlık seç veya ekle");
        }
        Intent launch=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
        if(h!=null)launch.putExtra("widgetHabitId",h.id);
        PendingIntent open=PendingIntent.getActivity(c,widgetId,launch,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        v.setOnClickPendingIntent(R.id.widget_root,open);
        mgr.updateAppWidget(widgetId,v);
    }
    @Override public void onUpdate(Context c,AppWidgetManager mgr,int[] ids){for(int id:ids)update(c,mgr,id);}
    @Override public void onAppWidgetOptionsChanged(Context c,AppWidgetManager mgr,int id,android.os.Bundle opts){update(c,mgr,id);}
    @Override public void onDeleted(Context c,int[] ids){for(int id:ids)WidgetStore.remove(c,id);}
    @Override public void onReceive(Context c,Intent intent){
        super.onReceive(c,intent);
        String a=intent.getAction();
        if(Intent.ACTION_DATE_CHANGED.equals(a)||Intent.ACTION_TIME_CHANGED.equals(a)||Intent.ACTION_TIMEZONE_CHANGED.equals(a)||Intent.ACTION_LOCALE_CHANGED.equals(a)){
            WidgetStore.invalidate(c);refreshAll(c);
        }
    }
}
