package dev.cisey.fourseven.widgettest;

import android.app.Activity;
import android.appwidget.*;
import android.content.ComponentName;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.view.WindowInsets;
import android.os.Build;

/** CI-only, actual Android AppWidgetHost, never bundled in user APK. */
public final class WidgetHostActivity extends Activity {
    private AppWidgetHost host;
    private final ComponentName provider=new ComponentName("dev.cisey.fourseven.pilot","dev.cisey.fourseven.pilot.HabitWidget");
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        host=new AppWidgetHost(this,991);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        setContentView(root);
        if(Build.VERSION.SDK_INT>=35)root.setOnApplyWindowInsetsListener((v,insets)->{
            android.graphics.Insets i=insets.getInsets(WindowInsets.Type.systemBars());
            v.setPadding(i.left,i.top,i.right,i.bottom);return WindowInsets.CONSUMED;
        });
        AppWidgetManager mgr=AppWidgetManager.getInstance(this);
        for(int slot=0;slot<2;slot++){
            final String key="slot"+slot;
            int id=getPreferences(0).getInt(key,-1);
            if(id==-1||mgr.getAppWidgetInfo(id)==null){
                id=host.allocateAppWidgetId();
                if(!mgr.bindAppWidgetIdIfAllowed(id,provider)){
                    TextView err=new TextView(this);err.setText("Widget bind denied");root.addView(err);return;
                }
                getPreferences(0).edit().putInt(key,id).apply();
            }
            final int widgetId=id;
            AppWidgetHostView view=host.createView(this,id,mgr.getAppWidgetInfo(id));
            view.setAppWidget(id,mgr.getAppWidgetInfo(id));
            int hostHeightDp=getIntent().getIntExtra("hostHeightDp",156);
            int height=(int)(hostHeightDp*getResources().getDisplayMetrics().density+.5f);
            root.addView(view,new LinearLayout.LayoutParams(-1,height));
            int widthDp=(int)(getResources().getDisplayMetrics().widthPixels/getResources().getDisplayMetrics().density);
            Bundle options=new Bundle();
            options.putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH,Math.max(200,widthDp-16));
            options.putInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,Math.max(64,hostHeightDp-16));
            mgr.updateAppWidgetOptions(id,options);
            Button config=new Button(this);config.setText("Configure widget "+(slot+1));config.setAllCaps(false);
            config.setOnClickListener(v->{
                Intent cfg=new Intent(AppWidgetManager.ACTION_APPWIDGET_CONFIGURE)
                    .setComponent(new ComponentName("dev.cisey.fourseven.pilot","dev.cisey.fourseven.pilot.WidgetConfigActivity"))
                    .putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID,widgetId);
                startActivityForResult(cfg,widgetId);
            });root.addView(config,new LinearLayout.LayoutParams(-1,-2));
        }
    }
    @Override protected void onStart(){super.onStart();host.startListening();}
    @Override protected void onStop(){host.stopListening();super.onStop();}
}
