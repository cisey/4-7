package dev.cisey.fourseven.pilot;

import android.content.Context;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;

/** Native palettes share one generated source with the API 24+ rounded resources. */
final class WidgetPalette {
    static final String[] THEMES={"auto","light","dark","coral","ocean","lavender","amber"};
    final String key,label;
    final int background,text,muted,accent,onAccent,track,cell,goal,onGoal,goalText;
    private WidgetPalette(String[] a){
        key=a[0];label=a[1];background=color(a[2]);text=color(a[3]);muted=color(a[4]);accent=color(a[5]);
        onAccent=color(a[6]);track=color(a[7]);cell=color(a[8]);goal=color(a[9]);onGoal=color(a[10]);goalText=color(a[11]);
    }
    private static int color(String s){return Color.parseColor(s);}
    static boolean valid(String theme){for(String k:THEMES)if(k.equals(theme))return true;return false;}
    static int opacity(int n){return n>=30&&n<=100&&n%5==0?n:100;}
    static WidgetPalette of(String theme,boolean dark){
        String key="auto".equals(theme)?(dark?"auto_dark":"auto_light"):theme;
        for(String[] a:WidgetPaletteData.VALUES)if(a[0].equals(key))return new WidgetPalette(a);
        return of("auto",dark);
    }
    int bgId(Context c,int opacity){return resource(c,Integer.toString(opacity(opacity)));}
    int cellId(Context c,int state,boolean hit){
        return resource(c,state==1?(hit?"goal":"done"):state==2?"future":state==3?"today":"open");
    }
    private int resource(Context c,String suffix){
        int id=c.getResources().getIdentifier("widget_palette_"+key+"_"+suffix,"drawable",c.getPackageName());
        if(id==0)throw new IllegalStateException("Missing generated widget palette");
        return id;
    }
    int translucent(int opacity){return (background&0x00FFFFFF)|(((255*opacity(opacity)+50)/100)<<24);}
    static GradientDrawable rounded(int fill,int stroke,float radius){
        GradientDrawable d=new GradientDrawable();d.setColor(fill);d.setStroke(1,stroke);d.setCornerRadius(radius);return d;
    }
}
