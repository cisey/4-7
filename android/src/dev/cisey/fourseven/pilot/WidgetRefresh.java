package dev.cisey.fourseven.pilot;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.util.Log;
import java.util.TimeZone;

/** One best-effort, inexact day-boundary wake for every bound widget together. */
final class WidgetRefresh {
    static final String ACTION="dev.cisey.fourseven.pilot.WIDGET_DAY_REFRESH";
    private static final String TAG="FourSevenWidget";
    private WidgetRefresh() {}

    private static PendingIntent operation(Context c,int extraFlags) {
        Intent intent=new Intent(c,HabitWidget.class).setAction(ACTION);
        return PendingIntent.getBroadcast(c,0,intent,
            PendingIntent.FLAG_IMMUTABLE|extraFlags);
    }

    static void arm(Context c) {
        AppWidgetManager widgets=AppWidgetManager.getInstance(c);
        if(widgets.getAppWidgetIds(new ComponentName(c,HabitWidget.class)).length==0) {
            cancel(c);return;
        }
        AlarmManager alarms=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
        if(alarms==null)return;
        long next=WidgetDayBoundary.next(System.currentTimeMillis(),TimeZone.getDefault());
        try {
            // No exact-alarm or boot permission. This one daily inexact alarm can
            // run during idle, but Android/OEM may batch or delay its delivery.
            // The same explicit immutable PendingIntent replaces the old plan.
            alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,next,
                operation(c,PendingIntent.FLAG_UPDATE_CURRENT));
            Log.i(TAG,"Inexact widget day refresh armed="+next);
        }catch(RuntimeException e) {
            // The existing widget update and time-change paths remain available.
            Log.w(TAG,"Could not arm widget day refresh");
        }
    }

    static void cancel(Context c) {
        AlarmManager alarms=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
        PendingIntent pending=operation(c,PendingIntent.FLAG_NO_CREATE);
        if(pending!=null) {
            if(alarms!=null)alarms.cancel(pending);
            pending.cancel();
        }
    }
}
