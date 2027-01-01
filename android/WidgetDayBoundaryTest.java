package dev.cisey.fourseven.pilot;

import java.text.SimpleDateFormat;
import java.util.Locale;
import java.util.TimeZone;

/** Plain Java regression: local midnight across year, week and DST changes. */
public final class WidgetDayBoundaryTest {
    private static void expect(String zone, String now, String expected, long hours) throws Exception {
        TimeZone tz=TimeZone.getTimeZone(zone);
        SimpleDateFormat f=new SimpleDateFormat("yyyy-MM-dd HH:mm:ss",Locale.US);
        f.setTimeZone(tz);f.setLenient(false);
        long start=f.parse(now).getTime(), due=WidgetDayBoundary.next(start,tz);
        if(!f.format(due).equals(expected)||due<=start||
            (hours>=0 && due-start!=hours*3_600_000L))
            throw new AssertionError(zone+" "+now+" -> "+f.format(due));
    }
    public static void main(String[] args)throws Exception {
        expect("Europe/Istanbul","2026-12-31 23:59:59","2027-01-01 00:00:00",-1);
        expect("Europe/Istanbul","2027-01-03 00:00:00","2027-01-04 00:00:00",24);
        expect("America/New_York","2027-03-14 00:00:00","2027-03-15 00:00:00",23);
        expect("America/New_York","2027-11-07 00:00:00","2027-11-08 00:00:00",25);
        expect("Asia/Kathmandu","2027-01-01 21:00:00","2027-01-02 00:00:00",3);
        expect("Pacific/Apia","2011-12-29 23:00:00","2011-12-31 00:00:00",1);
        // A transition at midnight: the earliest available local next-day time
        // is 01:00, not the previous date or a fixed 24-hour offset.
        expect("America/Sao_Paulo","2018-11-03 23:00:00","2018-11-04 01:00:00",1);
        System.out.println("PASS local civil midnight / year / week / DST / date line");
    }
}
