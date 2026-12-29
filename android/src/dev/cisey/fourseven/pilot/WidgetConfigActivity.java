package dev.cisey.fourseven.pilot;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;

/** Choose up to three display-only habits independently for each widget. */
public final class WidgetConfigActivity extends Activity {
    private int widgetId;
    private final List<String> ids=new ArrayList<>();
    private final List<CheckBox> checks=new ArrayList<>();
    private Button save;
    private CheckBox coral;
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
        TextView title=new TextView(this);title.setText("Widget için alışkanlıklar");title.setTextSize(22);list.addView(title);
        TextView note=new TextView(this);note.setText("En fazla 3 alışkanlık seç.");list.addView(note);
        coral=new CheckBox(this);coral.setText("Mercan tema");
        coral.setChecked(WidgetStore.coral(this,widgetId));
        coral.setMinHeight((int)(44*getResources().getDisplayMetrics().density+.5f));
        list.addView(coral);
        Button auto=new Button(this);auto.setAllCaps(false);auto.setText("İlk 3 aktif alışkanlık");auto.setOnClickListener(v->finishSelection(new ArrayList<>()));list.addView(auto);
        WidgetStore.Snapshot s=WidgetStore.read(this);
        List<String> selected=WidgetStore.selected(this,widgetId);
        if(WidgetStore.fresh(this,s)){
            for(WidgetStore.Habit h:s.habits){
                CheckBox b=new CheckBox(this);b.setText(h.name);b.setChecked(selected.contains(h.id));
                b.setMinHeight((int)(44*getResources().getDisplayMetrics().density+.5f));ids.add(h.id);checks.add(b);
                b.setOnCheckedChangeListener((view,checked)->refresh());list.addView(b);
            }
        }
        if(checks.isEmpty()){
            TextView message=new TextView(this);message.setText("Önce 4/7’yi açıp güncel alışkanlıklarını yükle.");list.addView(message);
        }
        save=new Button(this);save.setAllCaps(false);save.setText("Seçimi kaydet");save.setOnClickListener(v->finishSelection(chosen()));list.addView(save);
        refresh();
    }
    private List<String> chosen(){
        List<String> result=new ArrayList<>();
        for(int i=0;i<checks.size();i++)if(checks.get(i).isChecked()&&result.size()<3)result.add(ids.get(i));
        return result;
    }
    private void refresh(){
        int n=chosen().size();
        for(CheckBox b:checks)b.setEnabled(b.isChecked()||n<3);
        if(save!=null)save.setEnabled(n>0);
    }
    private void finishSelection(List<String> selection){
        WidgetStore.select(this,widgetId,selection,coral.isChecked());
        HabitWidget.update(this,AppWidgetManager.getInstance(this),widgetId);
        setResult(RESULT_OK,new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId));finish();
    }
}
