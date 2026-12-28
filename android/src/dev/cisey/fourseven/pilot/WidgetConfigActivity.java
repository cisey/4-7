package dev.cisey.fourseven.pilot;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** Choose a display-only habit for this individual widget. */
public final class WidgetConfigActivity extends Activity {
    private int widgetId;
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        setResult(RESULT_CANCELED);
        widgetId=getIntent().getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,AppWidgetManager.INVALID_APPWIDGET_ID);
        AppWidgetProviderInfo info=AppWidgetManager.getInstance(this).getAppWidgetInfo(widgetId);
        if(info==null||!new ComponentName(this,HabitWidget.class).equals(info.provider)){finish();return;}
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        int margin=(int)(16*getResources().getDisplayMetrics().density+.5f);list.setPadding(margin,margin,margin,margin);
        scroll.addView(list);setContentView(scroll);
        TextView title=new TextView(this);title.setText("Widget için alışkanlık");title.setTextSize(22);list.addView(title);
        addChoice(list,"İlk aktif alışkanlık","");
        WidgetStore.Snapshot s=WidgetStore.read(this);
        if(s!=null)for(WidgetStore.Habit h:s.habits)addChoice(list,h.name,h.id);
        if(s==null||s.habits.isEmpty()){
            TextView message=new TextView(this);message.setText("Önce 4/7’ye bir alışkanlık ekleyebilirsin.");list.addView(message);
        }
    }
    private void addChoice(LinearLayout list,String label,String id){
        Button b=new Button(this);b.setText(label);b.setAllCaps(false);
        b.setOnClickListener(v->{
            WidgetStore.select(this,widgetId,id);
            HabitWidget.update(this,AppWidgetManager.getInstance(this),widgetId);
            setResult(RESULT_OK,new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId));finish();
        });
        list.addView(b,new LinearLayout.LayoutParams(-1,-2));
    }
}
