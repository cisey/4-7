package dev.cisey.fourseven.pilot;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.os.Build;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.os.Bundle;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;

/** Choose display-only habits independently for each widget; height limits rendering, not selection. */
public final class WidgetConfigActivity extends Activity {
    private int widgetId;
    private final List<String> ids=new ArrayList<>();
    private final List<CheckBox> checks=new ArrayList<>();
    private Button save;
    private CheckBox coral;
    private int text, muted, accent, surface, disabled, onAccent;
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        setResult(RESULT_CANCELED);
        widgetId=getIntent().getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,AppWidgetManager.INVALID_APPWIDGET_ID);
        AppWidgetProviderInfo info=AppWidgetManager.getInstance(this).getAppWidgetInfo(widgetId);
        if(info==null||!new ComponentName(this,HabitWidget.class).equals(info.provider)){finish();return;}
        WidgetStore.Snapshot s=WidgetStore.read(this);
        boolean fresh=WidgetStore.fresh(this,s),dark=s!=null&&s.dark;
        List<String> selected=WidgetStore.selected(this,widgetId);
        int background=Color.parseColor(dark?"#141B19":"#F5F5F1");
        text=Color.parseColor(dark?"#EDF5F0":"#24302C");muted=Color.parseColor(dark?"#B8C9BF":"#52635B");
        accent=Color.parseColor(dark?"#7FD7B3":"#17684F");surface=Color.parseColor(dark?"#244638":"#E0F1E8");
        disabled=Color.parseColor(dark?"#394741":"#D3DDD7");onAccent=Color.parseColor(dark?"#14241D":"#FFFFFF");
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setBackgroundColor(background);
        LinearLayout list=new LinearLayout(this);list.setOrientation(LinearLayout.VERTICAL);
        int margin=(int)(16*getResources().getDisplayMetrics().density+.5f);list.setPadding(margin,margin,margin,margin);
        scroll.addView(list);setContentView(scroll);
        if(Build.VERSION.SDK_INT>=35){
            scroll.setOnApplyWindowInsetsListener((v,insets)->{
                android.graphics.Insets i=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                v.setPadding(i.left,i.top,i.right,i.bottom);return WindowInsets.CONSUMED;
            });scroll.requestApplyInsets();
        }
        getWindow().setStatusBarColor(background);getWindow().setNavigationBarColor(background);
        if(Build.VERSION.SDK_INT>=30){
            WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null){int mask=WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(dark?0:mask,mask);}
        }else{
            int flags=dark?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            if(Build.VERSION.SDK_INT>=26&&!dark)flags|=View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            getWindow().getDecorView().setSystemUiVisibility(flags);
        }
        TextView title=new TextView(this);title.setText("Widget için alışkanlıklar");title.setTextSize(22);title.setTextColor(text);list.addView(title);
        TextView note=new TextView(this);note.setText("Görmek istediğin alışkanlıkları seç. Boyuta sığanlar gösterilir.");note.setTextColor(muted);list.addView(note);
        coral=new CheckBox(this);coral.setText("Mercan tema");
        coral.setChecked(WidgetStore.coral(this,widgetId));
        coral.setMinHeight((int)(44*getResources().getDisplayMetrics().density+.5f));
        styleCheck(coral);coral.setEnabled(fresh);list.addView(coral);
        Button auto=new Button(this);auto.setAllCaps(false);auto.setText("Tüm aktif alışkanlıklar");auto.setOnClickListener(v->finishSelection(new ArrayList<>()));styleButton(auto,false);auto.setEnabled(fresh);list.addView(auto);
        if(fresh){
            for(WidgetStore.Habit h:s.habits){
                CheckBox b=new CheckBox(this);b.setText(h.name);b.setChecked(selected.contains(h.id));styleCheck(b);
                b.setMinHeight((int)(44*getResources().getDisplayMetrics().density+.5f));ids.add(h.id);checks.add(b);
                b.setOnCheckedChangeListener((view,checked)->refresh());list.addView(b);
            }
        }
        if(checks.isEmpty()){
            TextView message=new TextView(this);message.setText(fresh?"Henüz aktif alışkanlık yok.":"Önce 4/7’yi açıp güncel alışkanlıklarını yükle. Mevcut seçimin korunur.");message.setTextColor(muted);list.addView(message);
        }
        save=new Button(this);save.setAllCaps(false);save.setText("Seçimi kaydet");save.setOnClickListener(v->finishSelection(chosen()));styleButton(save,true);list.addView(save);
        refresh();
    }
    private void styleCheck(CheckBox b){
        b.setTextColor(text);b.setButtonTintList(new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{android.R.attr.state_checked},{}},new int[]{muted,accent,muted}));
    }
    private void styleButton(Button b,boolean primary){
        b.setMinHeight((int)(44*getResources().getDisplayMetrics().density+.5f));
        b.setBackgroundTintList(new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{}},new int[]{disabled,primary?accent:surface}));
        b.setTextColor(new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{}},new int[]{muted,primary?onAccent:accent}));
    }
    private List<String> chosen(){
        List<String> result=new ArrayList<>();
        for(int i=0;i<checks.size();i++)if(checks.get(i).isChecked())result.add(ids.get(i));
        return result;
    }
    private void refresh(){
        int n=chosen().size();
        if(save!=null)save.setEnabled(n>0);
    }
    private void finishSelection(List<String> selection){
        // The projection may become stale while configuration is open (midnight/timezone).
        // Never replace an explicit selection with an incomplete stale selection.
        if(!WidgetStore.fresh(this,WidgetStore.read(this))){android.widget.Toast.makeText(this,"Önce 4/7’yi aç. Mevcut seçimin korunuyor.",android.widget.Toast.LENGTH_LONG).show();return;}
        WidgetStore.select(this,widgetId,selection,coral.isChecked());
        HabitWidget.update(this,AppWidgetManager.getInstance(this),widgetId);
        setResult(RESULT_OK,new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId));finish();
    }
}
