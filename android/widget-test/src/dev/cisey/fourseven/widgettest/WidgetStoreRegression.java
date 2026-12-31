package dev.cisey.fourseven.widgettest;

import android.app.Activity;
import android.app.Instrumentation;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Bundle;
import java.lang.reflect.Method;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** Disposable emulator only: test the real store with its actual bound widget. */
public final class WidgetStoreRegression extends Instrumentation {
    @Override public void onCreate(Bundle args){super.onCreate(args);start();}
    private static Method method(Class<?> type,String name,Class<?>... args)throws Exception{
        Method m=type.getDeclaredMethod(name,args);m.setAccessible(true);return m;
    }
    private static void require(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    @Override public void onStart(){
        Bundle result=new Bundle();
        try{
            Context c=getTargetContext();
            Class<?> store=c.getClassLoader().loadClass("dev.cisey.fourseven.pilot.WidgetStore");
            int[] ids=AppWidgetManager.getInstance(c).getAppWidgetIds(new ComponentName(c.getPackageName(),c.getPackageName()+".HabitWidget"));
            require(ids.length>=2,"expected two real bound widgets");
            int id=ids[0];
            Method select=method(store,"select",Context.class,int.class,List.class,String.class,int.class);
            Method read=method(store,"read",Context.class);
            Object draft=read.invoke(null,c);
            require(draft!=null,"expected current snapshot");
            require((Boolean)method(store,"fresh",Context.class,draft.getClass()).invoke(null,c,draft),"snapshot unexpectedly stale before test");
            require(!(Boolean)select.invoke(null,c,id,Collections.singletonList("nonexistent-habit"),"ocean",40),"missing habit accepted");
            require(!(Boolean)select.invoke(null,c,AppWidgetManager.INVALID_APPWIDGET_ID,Collections.emptyList(),"amber",40),"invalid widget accepted");
            SharedPreferences prefs=c.getSharedPreferences("widget_config",Context.MODE_PRIVATE);
            Map<String,?> before=prefs.getAll();
            // An authoritative sync can begin AFTER the configuration screen read
            // its fresh draft. Invoking real beginSync marks the snapshot stale.
            String sync=(String)method(store,"beginSync",Context.class).invoke(null,c);
            require(!sync.isEmpty(),"beginSync failed");
            require(!(Boolean)select.invoke(null,c,id,Collections.emptyList(),"amber",40),"stale draft committed");
            require(before.equals(prefs.getAll()),"stale save changed preferences");
            result.putString("stream","PASS store stale guard\n");finish(Activity.RESULT_OK,result);
        }catch(Throwable t){
            result.putString("stream","FAIL store stale guard: "+t.toString()+"\n");finish(Activity.RESULT_CANCELED,result);
        }
    }
}
