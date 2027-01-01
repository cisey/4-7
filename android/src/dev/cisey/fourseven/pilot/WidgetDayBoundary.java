package dev.cisey.fourseven.pilot;

import java.util.Calendar;
import java.util.Locale;
import java.util.TimeZone;

/** Civil-day scheduling only. Independent of Android and the habit model. */
final class WidgetDayBoundary {
    private WidgetDayBoundary() {}

    static long next(long now, TimeZone zone) {
        Calendar day=Calendar.getInstance(zone,Locale.US);
        day.setTimeInMillis(now);
        day.add(Calendar.DATE,1);
        day.set(Calendar.HOUR_OF_DAY,0);
        day.set(Calendar.MINUTE,0);
        day.set(Calendar.SECOND,0);
        day.set(Calendar.MILLISECOND,0);
        long candidate=day.getTimeInMillis();
        // Calendar may choose the second occurrence of a repeated midnight.
        // Prefer the earlier occurrence only if it is the same civil day.
        long adjustment=(long)zone.getOffset(candidate-86_400_000L)-zone.getOffset(candidate);
        if(adjustment>0) {
            long earlier=candidate-adjustment;
            Calendar test=Calendar.getInstance(zone,Locale.US);test.setTimeInMillis(earlier);
            if(earlier>now && test.get(Calendar.ERA)==day.get(Calendar.ERA)
                && test.get(Calendar.YEAR)==day.get(Calendar.YEAR)
                && test.get(Calendar.DAY_OF_YEAR)==day.get(Calendar.DAY_OF_YEAR))candidate=earlier;
        }
        return candidate;
    }
}
