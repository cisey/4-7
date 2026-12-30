package dev.cisey.fourseven.widgettest;

import android.app.Activity;
import android.appwidget.*;
import android.content.ComponentName;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ImageView;
import android.graphics.Bitmap;
import android.graphics.drawable.BitmapDrawable;
import android.view.View;
import android.view.ViewGroup;
import android.util.Log;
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
        if(getIntent().getBooleanExtra("verifyProgress",false))
            root.postDelayed(()-> {
                try {
                    int rows=verifyProgress(root);
                    if(rows<3)throw new AssertionError("too few rows: "+rows);
                    Log.i("FourSevenProgress","PASS actual widget progress bitmaps: "+rows+" rows");
                } catch(Throwable e){Log.e("FourSevenProgress","FAIL actual widget progress",e);}
            },1500);
        if(getIntent().getBooleanExtra("verifyTiles",false))
            root.postDelayed(()-> {
                try {
                    int rows=verifyTiles(root,getResources().getDisplayMetrics().density);
                    if(rows<3)throw new AssertionError("too few visible rows: "+rows);
                    Log.i("FourSevenTiles","PASS actual compact day tiles: "+rows+" rows");
                } catch(Throwable e){Log.e("FourSevenTiles","FAIL actual compact day tiles",e);}
            },1500);
    }
    private static int verifyTiles(View view,float density) {
        if(resourceName(view).equals("widget_row")) {
            int rowHeight=view.getHeight();
            if(!view.isClickable())throw new AssertionError("row no longer clickable");
            for(int i=0;i<7;i++) {
                View tile=named(view,"widget_day"+i);
                if(tile==null||tile.getWidth()<=0||tile.getHeight()<=0)
                    throw new AssertionError("missing or clipped day tile");
                int w=tile.getWidth(),h=tile.getHeight();
                if(h>Math.round(28*density)+1||h>w+Math.round(2*density)+1
                    ||rowHeight<h+Math.round(4*density)-1)
                    throw new AssertionError("tall tile "+w+"x"+h+" row "+rowHeight);
            }
            return 1;
        }
        int rows=0;
        if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++)
            rows+=verifyTiles(((ViewGroup)view).getChildAt(i),density);
        return rows;
    }
    private static String resourceName(View view){
        if(view.getId()==View.NO_ID)return "";
        try{return view.getResources().getResourceEntryName(view.getId());}
        catch(Exception ignored){return "";}
    }
    private static View named(View v,String name){
        if(resourceName(v).equals(name))return v;
        if(v instanceof ViewGroup)for(int i=0;i<((ViewGroup)v).getChildCount();i++){
            View match=named(((ViewGroup)v).getChildAt(i),name);if(match!=null)return match;
        }
        return null;
    }
    private static int verifyProgress(View view){
        if(resourceName(view).equals("widget_row")){
            TextView count=(TextView)named(view,"widget_count");
            ImageView bar=(ImageView)named(view,"widget_progress");
            if(bar==null||count==null)throw new AssertionError("missing progress or count");
            String value=count.getText().toString();
            if(value.startsWith("Ⅱ")){
                if(bar.getVisibility()!=View.GONE)throw new AssertionError("paused bar visible");
                return 1;
            }
            if(bar.getVisibility()!=View.VISIBLE||!(bar.getDrawable() instanceof BitmapDrawable))
                throw new AssertionError("no rendered progress");
            String[] parts=value.split("/");
            int n=Integer.parseInt(parts[0]),target=Integer.parseInt(parts[1]);
            Bitmap bmp=((BitmapDrawable)bar.getDrawable()).getBitmap();
            int w=bmp.getWidth(),h=bmp.getHeight();
            if(w<16||h<2)throw new AssertionError("tiny bitmap");
            float edge=w*Math.min(1f,(float)n/target);
            // Compare interior pixels away from antialiasing at the rounded ends.
            if(n==0||n>=target){
                if(bmp.getPixel(w/4,h/2)!=bmp.getPixel(w*3/4,h/2))throw new AssertionError("non-uniform empty/full bar");
            }else{
                int left=Math.max(2,(int)(edge/2));
                int right=Math.min(w-3,(int)((edge+w)/2));
                if(bmp.getPixel(left,h/2)==bmp.getPixel(right,h/2))throw new AssertionError("partial bar missing fill");
            }
            return 1;
        }
        int rows=0;
        if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++)
            rows+=verifyProgress(((ViewGroup)view).getChildAt(i));
        return rows;
    }
    @Override protected void onStart(){super.onStart();host.startListening();}
    @Override protected void onStop(){host.stopListening();super.onStop();}
}
