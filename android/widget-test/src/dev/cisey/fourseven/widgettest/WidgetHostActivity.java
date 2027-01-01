package dev.cisey.fourseven.widgettest;

import android.app.Activity;
import android.appwidget.*;
import android.content.ComponentName;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ImageView;
import android.widget.RemoteViews;
import android.graphics.drawable.Drawable;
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
        if(getIntent().hasExtra("previewMode")){
            showPickerPreview(root,mgr,getIntent().getStringExtra("previewMode"));return;
        }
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
        if(getIntent().hasExtra("verifyPaletteSlot"))
            root.postDelayed(()->{
                try {verifyPalette(root,getIntent().getIntExtra("verifyPaletteSlot",0),getIntent());
                    Log.i("FourSevenPalette","PASS actual palette and background-only opacity");}
                catch(Throwable e){Log.e("FourSevenPalette","FAIL actual palette",e);}
            },1500);
        if(getIntent().hasExtra("verifyOverflowRows"))
            root.postDelayed(()->{
                try{
                    verifyOverflow(root,getIntent().getIntExtra("verifyOverflowRows",0),
                            getIntent().getIntExtra("verifyOverflowHidden",0));
                    Log.i("FourSevenOverflow","PASS actual bottom overflow count, location and accent");
                }catch(Throwable e){Log.e("FourSevenOverflow","FAIL actual bottom overflow",e);}
            },1500);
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
    private void showPickerPreview(LinearLayout root,AppWidgetManager mgr,String mode){
        try {
            AppWidgetProviderInfo info=null;
            for(AppWidgetProviderInfo item:mgr.getInstalledProviders())if(provider.equals(item.provider)){info=item;break;}
            if(info==null||info.previewImage==0)throw new AssertionError("missing provider or bitmap fallback");
            Drawable image=info.loadPreviewImage(this,getResources().getDisplayMetrics().densityDpi);
            if(image==null||image.getIntrinsicWidth()<=0||image.getIntrinsicHeight()<=0)
                throw new AssertionError("invalid fallback drawable");
            int height=Math.round(156*getResources().getDisplayMetrics().density);
            if("image".equals(mode)){
                ImageView show=new ImageView(this);show.setImageDrawable(image);show.setScaleType(ImageView.ScaleType.FIT_CENTER);
                root.addView(show,new LinearLayout.LayoutParams(-1,height));
                show.setContentDescription("Synthetic picker fallback image");
                Log.i("FourSevenPickerTest","PASS actual metadata previewImage and fallback drawable");return;
            }
            if(Build.VERSION.SDK_INT<31||info.previewLayout==0||info.previewLayout==info.initialLayout)
                throw new AssertionError("missing dedicated scalable picker layout");
            RemoteViews preview=null;
            String source="previewLayout";
            if("generated".equals(mode)&&Build.VERSION.SDK_INT>=35){
                try {
                    preview=mgr.getWidgetPreview(provider,android.os.Process.myUserHandle(),AppWidgetProviderInfo.WIDGET_CATEGORY_HOME_SCREEN);
                    if(preview!=null)source="generated";
                } catch(RuntimeException inaccessible) {
                    Log.w("FourSevenPickerTest","Host cannot retrieve generated preview; using verified metadata fallback");
                }
            }
            if(preview==null)preview=new RemoteViews(provider.getPackageName(),info.previewLayout);
            View actual=preview.apply(this,root);
            root.addView(actual,new LinearLayout.LayoutParams(-1,height));
            String labels=collectPreviewText(actual);
            for(String expected:new String[]{"4/7","Örnek","Kitap","Arapça","Yürüyüş","4/4","2/4","0/4"})
                if(!labels.contains(expected))throw new AssertionError("preview demo missing "+expected);
            if(labels.contains("ZZZPrivateDemo")||labels.contains("Güncel bilgi için aç"))
                throw new AssertionError("private habit or empty runtime placeholder in preview");
            if(named(actual,"picker_preview_root")==null)throw new AssertionError("unexpected runtime layout");
            Log.i("FourSevenPickerTest","PASS actual synthetic preview render source="+source);
        } catch(Throwable e) {
            Log.e("FourSevenPickerTest","FAIL picker preview",e);
            TextView error=new TextView(this);error.setText("Preview failed");root.addView(error);
        }
    }
    private static String collectPreviewText(View view){
        String text=view instanceof TextView?((TextView)view).getText().toString():"";
        if(view instanceof ViewGroup)for(int i=0;i<((ViewGroup)view).getChildCount();i++)
            text+=" "+collectPreviewText(((ViewGroup)view).getChildAt(i));
        return text;
    }
    private static void verifyOverflow(LinearLayout root,int rowCount,int hidden){
        View widget=named(root.getChildAt(0),"widget_root");
        ViewGroup rows=(ViewGroup)named(widget,"widget_rows");
        TextView footer=(TextView)named(widget,"widget_overflow"),status=(TextView)named(widget,"widget_status");
        if(rows.getChildCount()!=rowCount||footer==null||status==null)
            throw new AssertionError("wrong visible row or missing view");
        if(!status.getText().toString().matches("[0-9]{2}[.][0-9]{2}"))
            throw new AssertionError("date not separate: "+status.getText());
        if(hidden==0){if(footer.getVisibility()!=View.GONE)throw new AssertionError("phantom overflow footer");return;}
        if(footer.getVisibility()!=View.VISIBLE||!footer.isClickable()||!footer.getText().toString().equals("+"+hidden+" ↓")
           ||!footer.getContentDescription().toString().contains(hidden+" alışkanlık daha"))
            throw new AssertionError("wrong overflow count or action");
        android.graphics.Rect footerRect=new android.graphics.Rect(),rowRect=new android.graphics.Rect(),widgetRect=new android.graphics.Rect();
        if(!footer.getGlobalVisibleRect(footerRect)||!rows.getGlobalVisibleRect(rowRect)||!widget.getGlobalVisibleRect(widgetRect)
           ||footerRect.height()<footer.getHeight()-1||footerRect.top<rowRect.bottom||footerRect.bottom>widgetRect.bottom
           ||footer.getLayout()==null||footer.getLayout().getEllipsisCount(0)!=0
           ||(footer.getGravity()&android.view.Gravity.RELATIVE_HORIZONTAL_GRAVITY_MASK)!=android.view.Gravity.END)
            throw new AssertionError("overflow indicator clipped or not bottom-end: "+footerRect+" rows "+rowRect+" widget "+widgetRect);
        TextView current=null;
        for(int i=0;i<7;i++){
            TextView day=(TextView)named(rows.getChildAt(0),"widget_day"+i);
            if(day.getContentDescription().toString().contains(", bugün"))current=day;
        }
        if(current==null||footer.getCurrentTextColor()!=current.getCurrentTextColor()
           ||footer.getCurrentTextColor()==status.getCurrentTextColor())throw new AssertionError("overflow not theme accent");
        verifyCountFits((TextView)named(rows.getChildAt(rowCount-1),"widget_count"));
    }
    private static int filled(View v){
        if(!(v.getBackground() instanceof android.graphics.drawable.GradientDrawable))
            throw new AssertionError("rounded background missing "+resourceName(v));
        return ((android.graphics.drawable.GradientDrawable)v.getBackground()).getColor().getDefaultColor();
    }
    private static int parse(String s){return android.graphics.Color.parseColor(s);}
    private void verifyPalette(LinearLayout root,int slot,Intent intent){
        View widget=named(root.getChildAt(slot*2),"widget_root");
        if(widget==null)throw new AssertionError("missing widget root");
        int bg=parse(intent.getStringExtra("expectedBg"));
        int text=parse(intent.getStringExtra("expectedText"));
        int accent=parse(intent.getStringExtra("expectedAccent"));
        int goal=parse(intent.getStringExtra("expectedGoal"));
        int cell=parse(intent.getStringExtra("expectedCell"));
        if(filled(widget)!=bg||widget.getAlpha()!=1f)throw new AssertionError("background opacity/color mismatch");
        if(((TextView)named(widget,"widget_title")).getCurrentTextColor()!=text)throw new AssertionError("title color mismatch");
        View rows=named(widget,"widget_rows");
        if(!(rows instanceof ViewGroup))throw new AssertionError("rows missing");
        int goals=0,done=0;
        for(int i=0;i<((ViewGroup)rows).getChildCount();i++){
            View row=((ViewGroup)rows).getChildAt(i);
            TextView count=(TextView)named(row,"widget_count");
            String countText=count.getText().toString();
            boolean hit=false;
            if(!countText.startsWith("Ⅱ")){
                String[] split=countText.split("/");hit=Integer.parseInt(split[0])>=Integer.parseInt(split[1]);
            }
            if(hit){
                goals++;if(!count.getContentDescription().toString().contains("hedef tamamlandı"))throw new AssertionError("goal marker description missing");
            }
            verifyGoalCount(row,count,hit);
            for(int j=0;j<7;j++){
                TextView day=(TextView)named(row,"widget_day"+j);
                int color=filled(day);
                boolean marked=day.getContentDescription().toString().endsWith("tamamlandı");
                if(marked)done++;
                if(color!=(marked?(hit?goal:accent):cell)||day.getAlpha()!=1f||(day.getCurrentTextColor()>>>24)!=255)
                    throw new AssertionError("cell not opaque / not expected palette");
            }
        }
        if(intent.getBooleanExtra("expectGoal",false)&&(goals==0||done==0))throw new AssertionError("goal fixture missing");
    }
    private static void verifyCountFits(TextView count){
        if(count==null||count.getWidth()<=0||count.getLayout()==null||count.getLayout().getLineCount()!=1||
            count.getLayout().getLineWidth(0)>count.getWidth()+1||
            count.getLayout().getEllipsisCount(0)!=0)throw new AssertionError("clipped or ellipsized numeric goal: "+(count==null?"missing":count.getText()));
    }
    private static void verifyGoalCount(View row,TextView count,boolean hit){
        verifyCountFits(count);
        if(named(row,"widget_goal_flame")!=null)throw new AssertionError("unexpected goal flame");
        String desc=count.getContentDescription().toString();
        if(!desc.contains(hit?"hedef tamamlandı":count.getText().toString().startsWith("Ⅱ")?"duraklatıldı":"hedef tamamlanmadı"))
            throw new AssertionError("goal state missing from accessible count");
    }
    private static int verifyTiles(View view,float density) {
        if(resourceName(view).equals("widget_row")) {
            int rowHeight=view.getHeight();
            if(!view.isClickable())throw new AssertionError("row no longer clickable");
            verifyCountFits((TextView)named(view,"widget_count"));
            if(named(view,"widget_goal_flame")!=null)throw new AssertionError("unexpected goal flame");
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
            String[] parts=value.replace(" ✓","").split("/");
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
