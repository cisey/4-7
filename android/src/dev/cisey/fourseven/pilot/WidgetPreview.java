package dev.cisey.fourseven.pilot;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProviderInfo;
import android.content.ComponentName;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;
import android.util.Log;
import android.widget.RemoteViews;

/** Picker-only synthetic preview. Never reads WidgetStore or user habit data. */
final class WidgetPreview {
    private static final int REVISION=1;
    private static final long RETRY_MS=60*60*1000L;
    private WidgetPreview(){}

    static synchronized void ensure(Context c) {
        // Android 12-14 use the scalable previewLayout; older hosts use
        // previewImage. Both also remain available as API35+ fallbacks.
        if(Build.VERSION.SDK_INT<35)return;
        SharedPreferences state=c.getSharedPreferences("widget_picker_preview",Context.MODE_PRIVATE);
        if(state.getInt("published_revision",0)==REVISION)return;
        long now=System.currentTimeMillis(),last=state.getLong("last_attempt",0L);
        if(last>0 && now>=last && now-last<RETRY_MS)return;
        state.edit().putLong("last_attempt",now).apply();
        try {
            AppWidgetManager mgr=AppWidgetManager.getInstance(c);
            RemoteViews demo=new RemoteViews(c.getPackageName(),R.layout.habit_widget_preview);
            boolean ok=mgr.setWidgetPreview(new ComponentName(c,HabitWidget.class),
                    AppWidgetProviderInfo.WIDGET_CATEGORY_HOME_SCREEN,demo);
            if(ok)state.edit().putInt("published_revision",REVISION).apply();
            Log.i("FourSevenPreview",ok?"Synthetic picker preview published":"Picker preview rate-limited; static fallback available");
        } catch(RuntimeException e) {
            // No provider or OEM failure may affect actual habit data or app launch.
            Log.w("FourSevenPreview","Picker preview unavailable; static fallback available");
        }
    }
}
