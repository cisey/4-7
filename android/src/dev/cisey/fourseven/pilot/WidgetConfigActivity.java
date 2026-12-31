package dev.cisey.fourseven.pilot;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** Draft configuration is separate from stored settings; only the one Save commits. */
public final class WidgetConfigActivity extends Activity {
    private int widgetId;
    private final List<WidgetStore.Habit> habits=new ArrayList<>();
    private final List<CheckBox> checks=new ArrayList<>();
    private final List<RadioButton> themeButtons=new ArrayList<>();
    private final List<LinearLayout> themePanels=new ArrayList<>();
    private final Set<String> draftIds=new LinkedHashSet<>();
    private Button save;
    private RadioButton all,custom;
    private SeekBar opacity;
    private TextView opacityValue;
    private LinearLayout preview;
    private String draftTheme;
    private boolean ready,fresh,dark,draftAuto,refreshing;
    private int text,muted,accent,surface,disabled,onAccent,background;
    @Override public void onCreate(Bundle state){
        super.onCreate(state);setResult(RESULT_CANCELED);
        widgetId=getIntent().getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,AppWidgetManager.INVALID_APPWIDGET_ID);
        AppWidgetProviderInfo info=AppWidgetManager.getInstance(this).getAppWidgetInfo(widgetId);
        if(info==null||!new ComponentName(this,HabitWidget.class).equals(info.provider)){finish();return;}
        WidgetStore.Snapshot s=WidgetStore.read(this);
        fresh=WidgetStore.fresh(this,s);dark=s!=null&&s.dark;
        List<String> selected=WidgetStore.selected(this,widgetId);
        if(fresh)habits.addAll(s.habits);
        draftAuto=selected.isEmpty();draftTheme=WidgetStore.theme(this,widgetId);
        if(draftAuto)for(WidgetStore.Habit h:habits)draftIds.add(h.id);else draftIds.addAll(selected);
        int initialOpacity=WidgetStore.opacity(this,widgetId);
        // Rotation/recreation retains draft only. It never commits an incomplete view.
        if(state!=null){
            draftAuto=state.getBoolean("auto",draftAuto);
            String savedTheme=state.getString("theme",draftTheme);
            if(WidgetPalette.valid(savedTheme))draftTheme=savedTheme;
            ArrayList<String> savedIds=state.getStringArrayList("ids");
            if(savedIds!=null){draftIds.clear();draftIds.addAll(savedIds);}
            initialOpacity=WidgetPalette.opacity(state.getInt("opacity",initialOpacity));
        }
        background=Color.parseColor(dark?"#141B19":"#F5F5F1");
        text=Color.parseColor(dark?"#EDF5F0":"#24302C");muted=Color.parseColor(dark?"#B8C9BF":"#52635B");
        accent=Color.parseColor(dark?"#7FD7B3":"#17684F");surface=Color.parseColor(dark?"#244638":"#E0F1E8");
        disabled=Color.parseColor(dark?"#394741":"#D3DDD7");onAccent=Color.parseColor(dark?"#14241D":"#FFFFFF");
        LinearLayout root=vertical();root.setBackgroundColor(background);
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);
        LinearLayout list=vertical();list.setPadding(dp(16),dp(16),dp(16),dp(12));scroll.addView(list);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);
        if(Build.VERSION.SDK_INT>=35){root.setOnApplyWindowInsetsListener((v,insets)->{
            android.graphics.Insets i=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
            v.setPadding(i.left,i.top,i.right,i.bottom);return WindowInsets.CONSUMED;});root.requestApplyInsets();}
        getWindow().setStatusBarColor(background);getWindow().setNavigationBarColor(background);
        if(Build.VERSION.SDK_INT>=30){
            WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null){int mask=WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(dark?0:mask,mask);}
        }else{int flags=dark?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;if(Build.VERSION.SDK_INT>=26&&!dark)flags|=View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;getWindow().getDecorView().setSystemUiVisibility(flags);}
        list.addView(label("Widget için alışkanlıklar",22,text,true));
        list.addView(label("Gösterilecek alışkanlıklar",15,text,true));
        RadioGroup mode=new RadioGroup(this);mode.setOrientation(LinearLayout.HORIZONTAL);
        all=new RadioButton(this);all.setId(View.generateViewId());all.setText("Tüm aktif");styleRadio(all);custom=new RadioButton(this);custom.setId(View.generateViewId());custom.setText("Seçtiklerim");styleRadio(custom);
        mode.addView(all,new RadioGroup.LayoutParams(0,-2,1));mode.addView(custom,new RadioGroup.LayoutParams(0,-2,1));list.addView(mode);
        mode.check(draftAuto?all.getId():custom.getId());mode.setOnCheckedChangeListener((g,id)->{draftAuto=id==all.getId();refresh();});
        for(WidgetStore.Habit h:habits){
            CheckBox b=new CheckBox(this);b.setText(h.name);b.setMinHeight(dp(44));styleCheck(b);checks.add(b);
            b.setOnCheckedChangeListener((v,on)->{if(refreshing)return;if(on)draftIds.add(h.id);else draftIds.remove(h.id);refresh();});
            list.addView(b);
        }
        list.addView(label(fresh?(habits.isEmpty()?"Henüz aktif alışkanlık yok.":"Widget boyutuna sığan alışkanlıklar gösterilir."):"Önce 4/7’yi açıp güncel alışkanlıklarını yükle. Mevcut seçimin korunur.",13,muted,false));
        list.addView(label("Widget teması",17,text,true));
        LinearLayout row=null;
        for(int i=0;i<WidgetPalette.THEMES.length;i++){
            String key=WidgetPalette.THEMES[i];WidgetPalette palette=WidgetPalette.of(key,dark);
            if(i%3==0){row=horizontal();list.addView(row);}
            LinearLayout panel=vertical();panel.setPadding(dp(4),dp(4),dp(4),dp(4));LinearLayout.LayoutParams cellParams=new LinearLayout.LayoutParams(0,-2,1);cellParams.setMargins(dp(3),dp(3),dp(3),dp(3));row.addView(panel,cellParams);
            LinearLayout bars=horizontal();for(int color:new int[]{palette.background,palette.accent,palette.goal}){
                View bar=new View(this);bar.setBackgroundColor(color);bars.addView(bar,new LinearLayout.LayoutParams(0,dp(15),1));}
            panel.addView(bars);
            RadioButton choice=new RadioButton(this);choice.setText(palette.label);choice.setTextSize(12);choice.setMinHeight(dp(44));choice.setButtonDrawable(null);choice.setGravity(Gravity.CENTER);choice.setTextColor(text);
            themeButtons.add(choice);themePanels.add(panel);panel.addView(choice,new LinearLayout.LayoutParams(-1,-2));
            choice.setOnClickListener(v->{draftTheme=key;refresh();});bars.setOnClickListener(v->{draftTheme=key;refresh();});
            if(i==WidgetPalette.THEMES.length-1)for(int j=i%3+1;j<3;j++)row.addView(new View(this),new LinearLayout.LayoutParams(0,1,1));
        }
        list.addView(label("Her widget için ayrı tema seçilebilir.",13,muted,false));
        LinearLayout opacityLine=horizontal();TextView opacityLabel=label("Arka plan opaklığı",15,text,true);opacityLine.addView(opacityLabel,new LinearLayout.LayoutParams(0,-2,1));
        opacityValue=label("",13,accent,true);opacityLine.addView(opacityValue);list.addView(opacityLine);
        opacity=new SeekBar(this);opacity.setMax(14);opacity.setProgress((initialOpacity-30)/5);opacity.setMinHeight(dp(44));opacity.setContentDescription("Arka plan opaklığı");opacity.setProgressTintList(ColorStateList.valueOf(accent));opacity.setThumbTintList(ColorStateList.valueOf(accent));list.addView(opacity);
        opacity.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar b,int v,boolean user){refresh();}public void onStartTrackingTouch(SeekBar b){}public void onStopTrackingTouch(SeekBar b){}});
        LinearLayout ends=horizontal();ends.addView(label("Şeffaf",12,muted,false),new LinearLayout.LayoutParams(0,-2,1));ends.addView(label("Opak",12,muted,false));list.addView(ends);
        list.addView(label("Canlı önizleme",17,text,true));
        LinearLayout wallpaper=vertical();wallpaper.setPadding(dp(10),dp(10),dp(10),dp(10));wallpaper.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{Color.rgb(112,143,141),Color.rgb(41,61,79),Color.rgb(127,118,87)}));
        preview=vertical();preview.setPadding(dp(10),dp(8),dp(10),dp(8));wallpaper.addView(preview,new LinearLayout.LayoutParams(-1,-2));list.addView(wallpaper);
        list.addView(label("Duvar kağıdına göre okunabilirlik için opaklığı artırabilirsin.",13,muted,false));
        LinearLayout footer=horizontal();footer.setPadding(dp(12),dp(6),dp(12),dp(10));Button cancel=new Button(this);cancel.setAllCaps(false);cancel.setText("Vazgeç");styleButton(cancel,false);cancel.setOnClickListener(v->finish());
        save=new Button(this);save.setAllCaps(false);save.setText("Seçimi kaydet");styleButton(save,true);save.setOnClickListener(v->finishSelection());
        footer.addView(cancel,new LinearLayout.LayoutParams(0,-2,1));footer.addView(save,new LinearLayout.LayoutParams(0,-2,2));root.addView(footer);
        ready=true;refresh();
    }
    private int dp(float n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
    private LinearLayout vertical(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);return l;}
    private LinearLayout horizontal(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.HORIZONTAL);return l;}
    private TextView label(String s,int size,int color,boolean bold){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);if(bold)t.setTypeface(null,android.graphics.Typeface.BOLD);return t;}
    private ColorStateList checkTint(){return new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{android.R.attr.state_checked},{}},new int[]{muted,accent,muted});}
    private void styleCheck(CheckBox b){b.setTextColor(text);b.setButtonTintList(checkTint());}
    private void styleRadio(RadioButton b){b.setTextColor(text);b.setButtonTintList(checkTint());b.setMinHeight(dp(44));}
    private void styleButton(Button b,boolean primary){
        b.setMinHeight(dp(48));b.setBackgroundTintList(new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{}},new int[]{disabled,primary?accent:surface}));
        b.setTextColor(new ColorStateList(new int[][]{{-android.R.attr.state_enabled},{}},new int[]{muted,primary?onAccent:accent}));}
    private int opacityValue(){return 30+5*opacity.getProgress();}
    private List<String> chosen(){List<String> ids=new ArrayList<>();for(WidgetStore.Habit h:habits)if(draftIds.contains(h.id))ids.add(h.id);return ids;}
    private void refresh(){
        if(!ready||refreshing)return;refreshing=true;
        List<String> selection=chosen();
        for(int i=0;i<checks.size();i++){CheckBox b=checks.get(i);b.setEnabled(fresh&&!draftAuto);b.setChecked(draftAuto||selection.contains(habits.get(i).id));}
        for(int i=0;i<themeButtons.size();i++){
            boolean checked=WidgetPalette.THEMES[i].equals(draftTheme);RadioButton b=themeButtons.get(i);b.setChecked(checked);
            themePanels.get(i).setBackground(WidgetPalette.rounded(checked?surface:background,checked?accent:disabled,dp(8)));
        }
        save.setEnabled(fresh&&(draftAuto||!selection.isEmpty()));opacityValue.setText("%"+opacityValue());
        renderPreview(selection);refreshing=false;
    }
    private void renderPreview(List<String> selected){
        WidgetPalette p=WidgetPalette.of(draftTheme,dark);preview.setBackground(WidgetPalette.rounded(p.translucent(opacityValue()),p.track,dp(14)));preview.removeAllViews();
        preview.addView(label("4/7",14,p.text,true));
        int n=0;
        for(WidgetStore.Habit h:habits){
            if(!draftAuto&&!selected.contains(h.id))continue;if(n++>=3)break;
            boolean goal=!h.paused&&h.count>=h.target;LinearLayout row=horizontal();row.setGravity(Gravity.CENTER_VERTICAL);
            TextView name=label(h.name,12,p.text,true);name.setSingleLine(true);name.setEllipsize(android.text.TextUtils.TruncateAt.END);row.addView(name,new LinearLayout.LayoutParams(0,dp(28),3));
            for(int i=0;i<7;i++){boolean done=h.marks.charAt(i)=='1';TextView day=label(done?"✓":"·",11,done?(goal?p.onGoal:p.onAccent):p.muted,true);
                day.setGravity(Gravity.CENTER);day.setBackground(WidgetPalette.rounded(done?(goal?p.goal:p.accent):p.cell,p.track,dp(5)));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(22),1);lp.setMargins(dp(1),0,dp(1),0);row.addView(day,lp);}
            TextView count=label(h.count+"/"+h.target+(goal?" ✓":""),11,goal?p.goalText:p.accent,true);count.setGravity(Gravity.CENTER);row.addView(count,new LinearLayout.LayoutParams(0,dp(28),2));preview.addView(row);
        }
        if(n==0)preview.addView(label(fresh?"En az bir alışkanlık seç.":"Güncel bilgi için aç",13,p.muted,false));
    }
    @Override protected void onSaveInstanceState(Bundle b){
        super.onSaveInstanceState(b);if(!ready)return;b.putBoolean("auto",draftAuto);b.putString("theme",draftTheme);b.putStringArrayList("ids",new ArrayList<>(draftIds));b.putInt("opacity",opacityValue());
    }
    private void finishSelection(){
        AppWidgetManager manager=AppWidgetManager.getInstance(this);
        AppWidgetProviderInfo info=manager.getAppWidgetInfo(widgetId);
        WidgetStore.Snapshot current=WidgetStore.read(this);
        List<String> selection=draftAuto?new ArrayList<>():chosen();
        // Revalidate the live widget and complete explicit selection before commit.
        if(info==null||!new ComponentName(this,HabitWidget.class).equals(info.provider)||!WidgetStore.fresh(this,current)
            ||(!draftAuto&&(selection.isEmpty()||current.pickAll(selection).size()!=selection.size()))){
            android.widget.Toast.makeText(this,"Önce 4/7’yi aç. Mevcut seçimin korunuyor.",android.widget.Toast.LENGTH_LONG).show();return;}
        if(!WidgetStore.select(this,widgetId,selection,draftTheme,opacityValue()))return;
        HabitWidget.update(this,manager,widgetId);setResult(RESULT_OK,new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId));finish();
    }
}
