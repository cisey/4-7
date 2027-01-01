package dev.cisey.fourseven.pilot;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.util.TypedValue;
import android.view.View;
import android.widget.RemoteViews;
import java.util.ArrayList;
import java.util.List;

public final class HabitWidget extends AppWidgetProvider {
    private static final int[] DAY_IDS={R.id.widget_day0,R.id.widget_day1,R.id.widget_day2,R.id.widget_day3,R.id.widget_day4,R.id.widget_day5,R.id.widget_day6};
    private static final int[] HEAD_IDS={R.id.widget_header0,R.id.widget_header1,R.id.widget_header2,R.id.widget_header3,R.id.widget_header4,R.id.widget_header5,R.id.widget_header6};
    private static final String[] LABELS={"Paz","Pzt","Sal","Çar","Per","Cum","Cmt"};
    private static final String[] CORAL_LABELS={"Pz","Pt","Sa","Ça","Pe","Cu","Ct"};
    private static final String ACTION_MARK="dev.cisey.fourseven.pilot.WIDGET_MARK";
    private static final String ACTION_NOOP="dev.cisey.fourseven.pilot.WIDGET_NOOP";
    static void refreshAll(Context c){
        AppWidgetManager mgr=AppWidgetManager.getInstance(c);
        for(int id:mgr.getAppWidgetIds(new ComponentName(c,HabitWidget.class)))update(c,mgr,id);
        WidgetRefresh.arm(c);
    }
    private static PendingIntent open(Context c,int widgetId,String habit){
        Intent launch=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
        // A unique explicit PendingIntent for each row. No inter-widget extra collisions.
        launch.setData(Uri.parse("fourseven://widget/"+widgetId+"/"+(habit==null?"all":"habit/"+habit)));
        if(habit!=null)launch.putExtra("widgetHabitId",habit);
        return PendingIntent.getActivity(c,widgetId,launch,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    }
    private static PendingIntent dayTap(Context c,int widgetId,WidgetStore.Habit h,int index,WidgetStore.Snapshot s){
        boolean editable=h.editable.charAt(index)=='1';
        Intent mark=new Intent(c,HabitWidget.class).setAction(editable?ACTION_MARK:ACTION_NOOP);
        mark.setData(Uri.parse("fourseven://widget-day/"+widgetId+"/"+h.id+"/"+s.date+"/"+s.weekStart+"/"+s.offset+"/"+index))
            .putExtra("widgetId",widgetId).putExtra("habitId",h.id).putExtra("dayIndex",index)
            .putExtra("renderDate",s.date).putExtra("weekStart",s.weekStart).putExtra("offset",s.offset);
        return PendingIntent.getBroadcast(c,0,mark,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    }
    static void update(Context c,AppWidgetManager mgr,int widgetId){
        WidgetStore.Snapshot s=WidgetStore.read(c);
        List<String> selected=WidgetStore.selected(c,widgetId);
        boolean fresh=WidgetStore.fresh(c,s),dark=s!=null&&s.dark;
        WidgetPalette palette=WidgetPalette.of(WidgetStore.theme(c,widgetId),dark);
        int text=palette.text,muted=palette.muted,accent=palette.accent,onAccent=palette.onAccent;
        List<WidgetStore.Habit> habits=fresh?s.pickAll(selected):new ArrayList<>();
        // Host options are in dp. Use compact name weights for genuinely short labels,
        // and spend available height on separated day cells without clipping.
        Bundle options=mgr.getAppWidgetOptions(widgetId);
        int height=options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,0);
        int available=height>0?height:140;
        boolean shortNames=!habits.isEmpty() && habits.stream().allMatch(h->h.name.codePointCount(0,h.name.length())<=5);
        // Preserve a readable minimum row and reserve header/padding space.
        // Cap only extremely large launchers to bound RemoteViews IPC size.
        int maxRows=Math.max(1,Math.min(24,(available-46)/30));
        int hidden=Math.max(0,habits.size()-maxRows);
        if(hidden>0)habits=new ArrayList<>(habits.subList(0,maxRows));
        int rowDp=Math.max(30,Math.min(44,(available-46)/Math.max(1,habits.size())));
        // The widget's seven weekday tiles should look close to square, not
        // stretch vertically when a launcher gives the row extra height.
        // Estimate the measured weight slot after root and cell margins; the
        // full existing row retains its tap target and the same height.
        int width=options.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH,0);
        int slotWidth=(int)Math.floor((Math.max(200,width>0?width:320)-16-7*4)
                /(shortNames?10.1:11.5));
        int tileDp=Math.max(20,Math.min(28,Math.min(rowDp-4,slotWidth)));
        RemoteViews v=new RemoteViews(c.getPackageName(),shortNames?R.layout.habit_widget_short:R.layout.habit_widget);
        v.setInt(R.id.widget_root,"setBackgroundResource",palette.bgId(c,WidgetStore.opacity(c,widgetId)));
        v.setTextColor(R.id.widget_title,text);v.setTextColor(R.id.widget_status,muted);v.setTextColor(R.id.widget_empty,muted);
        String stamp=fresh?s.date.substring(8,10)+"."+s.date.substring(5,7):"Güncel bilgi için aç";
        v.setTextViewText(R.id.widget_status,stamp);
        v.setContentDescription(R.id.widget_status,(fresh?"Son görünüm: ":"")+stamp);
        v.setViewVisibility(R.id.widget_overflow,hidden>0?View.VISIBLE:View.GONE);
        if(hidden>0){
            v.setTextViewText(R.id.widget_overflow,"+"+hidden+" ↓");
            v.setTextColor(R.id.widget_overflow,accent);
            v.setContentDescription(R.id.widget_overflow,hidden+" alışkanlık daha; 4/7'yi aç");
            v.setOnClickPendingIntent(R.id.widget_overflow,open(c,widgetId,null));
        }
        // The 46dp row-budget already reserves a header/footer slot. Reduce
        // vertical padding only for a very short overflowing widget and always
        // reset it on a later resize (RemoteViews may reapply to the same view).
        float density=c.getResources().getDisplayMetrics().density;
        int horizontal=Math.round(8*density),vertical=Math.round((hidden>0&&available<80?2:8)*density);
        v.setViewPadding(R.id.widget_root,horizontal,vertical,horizontal,vertical);
        v.setViewVisibility(R.id.widget_headers,View.GONE);
        v.setViewVisibility(R.id.widget_empty,habits.isEmpty()?View.VISIBLE:View.GONE);
        v.setTextViewText(R.id.widget_empty,fresh?"Alışkanlık seç veya ekle":"Güncel bilgi için aç");
        v.removeAllViews(R.id.widget_rows);
        if(!habits.isEmpty()){
            for(int i=0;i<7;i++){
                String day=LABELS[(s.weekStart+i)%7];
                v.setTextViewText(HEAD_IDS[i],day);v.setTextColor(HEAD_IDS[i],i==s.todayIndex?accent:muted);
            }
            for(WidgetStore.Habit h:habits){
                RemoteViews row=new RemoteViews(c.getPackageName(),shortNames?R.layout.habit_widget_row_short:R.layout.habit_widget_row);
                if(Build.VERSION.SDK_INT>=31)row.setViewLayoutHeight(R.id.widget_row,rowDp,TypedValue.COMPLEX_UNIT_DIP);
                row.setTextViewText(R.id.widget_name,h.name);row.setTextColor(R.id.widget_name,text);
                boolean hit=!h.paused&&h.count>=h.target;
                int rowAccent=hit?palette.goalText:accent;
                // The name and numeric target remain intact. A tiny decorative bitmap
                // keeps RemoteViews compatibility across API 24+ without new dependencies.
                row.setViewVisibility(R.id.widget_progress,h.paused?View.GONE:View.VISIBLE);
                if(!h.paused) {
                    int track=palette.track;
                    row.setImageViewBitmap(R.id.widget_progress,progressBitmap(h.count,h.target,track,hit?palette.goal:accent));
                }
                row.setTextViewText(R.id.widget_count,(h.paused?"Ⅱ ":"")+h.count+"/"+h.target);
                row.setTextColor(R.id.widget_count,rowAccent);
                row.setContentDescription(R.id.widget_count,h.count+"/"+h.target+(h.paused?", duraklatıldı":hit?", hedef tamamlandı":", hedef tamamlanmadı"));
                for(int i=0;i<7;i++){
                    char mark=h.marks.charAt(i);
                    int state=mark=='1'?1:mark=='-'?2:i==s.todayIndex?3:0;
                    row.setTextViewText(DAY_IDS[i],mark=='1'?"✓":CORAL_LABELS[(s.weekStart+i)%7]);
                    row.setTextViewTextSize(DAY_IDS[i],TypedValue.COMPLEX_UNIT_SP,mark=='1'?13:10);
                    row.setTextColor(DAY_IDS[i],state==1?(hit?palette.onGoal:onAccent):state==3?accent:muted);
                    if(Build.VERSION.SDK_INT>=31)row.setViewLayoutHeight(DAY_IDS[i],tileDp,TypedValue.COMPLEX_UNIT_DIP);
                    row.setInt(DAY_IDS[i],"setBackgroundResource",palette.cellId(c,state,hit));
                    row.setContentDescription(DAY_IDS[i],h.name+", "+LABELS[(s.weekStart+i)%7]+(i==s.todayIndex?", bugün":"")+(mark=='1'?", tamamlandı":mark=='-'?", henüz gelmedi":h.editable.charAt(i)!='1'?", takip öncesi":", işaretlenmedi"));
                    // A child PendingIntent consumes even a future/untracked tap;
                    // the row and title remain separate app-opening shortcuts.
                    row.setOnClickPendingIntent(DAY_IDS[i],dayTap(c,widgetId,h,i,s));
                }
                row.setOnClickPendingIntent(R.id.widget_row,open(c,widgetId,h.id));
                v.addView(R.id.widget_rows,row);
            }
        }
        v.setOnClickPendingIntent(R.id.widget_status,open(c,widgetId,null));
        v.setOnClickPendingIntent(R.id.widget_root,open(c,widgetId,habits.size()==1&&hidden==0?habits.get(0).id:null));
        mgr.updateAppWidget(widgetId,v);
    }
    static Bitmap progressBitmap(int count,int target,int track,int accent){
        // A 96 x 4 transparent bitmap is scaled to the existing name-column area.
        // Clamp fill, keeping the exact numeric count even if the goal is exceeded.
        final int width=96,height=4;
        Bitmap bitmap=Bitmap.createBitmap(width,height,Bitmap.Config.ARGB_8888);
        Canvas canvas=new Canvas(bitmap);
        Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setColor(track);canvas.drawRoundRect(0,0,width,height,2,2,paint);
        if(target>0 && count>0) {
            float fill=width*Math.min(1f,(float)count/target);
            paint.setColor(accent);canvas.drawRoundRect(0,0,fill,height,Math.min(2,fill/2),2,paint);
        }
        return bitmap;
    }
    @Override public void onUpdate(Context c,AppWidgetManager mgr,int[] ids){
        for(int id:ids)update(c,mgr,id);WidgetRefresh.arm(c);
        android.util.Log.i("FourSevenWidget","Widget periodic refresh at="+System.currentTimeMillis());
    }
    @Override public void onEnabled(Context c){WidgetRefresh.arm(c);}
    @Override public void onDisabled(Context c){WidgetRefresh.cancel(c);}
    @Override public void onAppWidgetOptionsChanged(Context c,AppWidgetManager mgr,int id,android.os.Bundle opts){update(c,mgr,id);WidgetRefresh.arm(c);}
    @Override public void onDeleted(Context c,int[] ids){for(int id:ids)WidgetStore.remove(c,id);}
    @Override public void onReceive(Context c,Intent intent){
        String a=intent.getAction();
        if(ACTION_NOOP.equals(a)){refreshAll(c);return;}
        if(WidgetRefresh.ACTION.equals(a)){
            android.util.Log.i("FourSevenWidget","Inexact widget day refresh delivered at="+System.currentTimeMillis());
            refreshAll(c);return;
        }
        if(ACTION_MARK.equals(a)){
            WidgetStore.toggle(c,AppWidgetManager.getInstance(c),intent.getIntExtra("widgetId",-1),
                intent.getStringExtra("habitId"),intent.getIntExtra("dayIndex",-1),
                intent.getStringExtra("renderDate"),intent.getIntExtra("weekStart",-1),intent.getIntExtra("offset",9999));
            refreshAll(c);return;
        }
        super.onReceive(c,intent);
        if(Intent.ACTION_MY_PACKAGE_REPLACED.equals(a))WidgetPreview.ensure(c);
        if(Intent.ACTION_DATE_CHANGED.equals(a)||Intent.ACTION_TIME_CHANGED.equals(a)||Intent.ACTION_TIMEZONE_CHANGED.equals(a)||Intent.ACTION_LOCALE_CHANGED.equals(a)||Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)){
            android.util.Log.i("FourSevenWidget","Widget calendar event refresh at="+System.currentTimeMillis());
            // Time changes refresh the projection, not the transactional lock.
            // A real app write still invalidates its view via WidgetStore.
            refreshAll(c);
        }
    }
}
