"""Actual platform AppWidgetHost acceptance for three compact rows (not a mock)."""
import sys,time,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,dump,text,find,label,tap,button,add,has,screenshot,visible_button,visible_text,back

HOST="dev.cisey.fourseven.widgettest/.WidgetHostActivity"
APP="dev.cisey.fourseven.pilot/.MainActivity"
def host():shell("am","start","-W","-n",HOST)
def app():shell("am","start","-W","-n",APP)
def assert_widget(label_text):
    return find(lambda n:label_text in label(n) or label_text in n.attrib.get("content-desc",""))
def row_count(name):
    total=0
    for n in dump().iter("node"):
        b=list(map(int,re.findall(r"-?\d+",n.attrib.get("bounds",""))))
        if n.attrib.get("text")==name and len(b)==4 and b[2]>b[0] and b[3]>b[1]:total+=1
    return total
def wait_counts(expected):
    for _ in range(5):
        actual={name:row_count(name) for name in expected}
        if actual==expected:return
        time.sleep(1)
    raise AssertionError((expected,actual))
def host_width(width,height):
    shell("wm","size",f"{width}x{height}");time.sleep(1);host()
try:
    app();text("TestHabit",False)
    add("WidgetSecond");add("WidgetThird")
    host();assert_widget("TestHabit");assert_widget("1/4");assert_widget("WidgetSecond");assert_widget("WidgetThird")
    wait_counts({"TestHabit":2,"WidgetThird":2,"WidgetSecond":2})
    screenshot("05-three-rows-320")
    # Physical-coordinate taps on the actual AppWidgetHost, not direct intent invocation.
    # Both hosts display TestHabit in auto mode; a day mark must update both and
    # never launch MainActivity. The next app open reconciles the persisted journal.
    def host_foreground():
        resumes=[line for line in shell("dumpsys","activity","activities").splitlines()
                 if "mResumedActivity" in line or "topResumedActivity" in line]
        assert any("dev.cisey.fourseven.widgettest" in line for line in resumes),resumes
    def day_status(name,desc):
        return [v for v in dump().iter("node") if v.attrib.get("content-desc","").startswith(name+",")
            and ", bugün" in v.attrib.get("content-desc","") and v.attrib.get("content-desc","").endswith(desc)]
    today_done=day_status("TestHabit","tamamlandı")
    original=len(today_done)>0
    initial="tamamlandı" if original else "işaretlenmedi"
    expected="işaretlenmedi" if original else "tamamlandı"
    tile=day_status("TestHabit",initial)[0];assert tile.attrib.get("clickable")=="true",tile.attrib
    tap(tile)
    for _ in range(12):
        if len(day_status("TestHabit",expected))==2:break
        time.sleep(.5)
    assert len(day_status("TestHabit",expected))==2
    host_foreground();text("0/4" if original else "2/4",False)
    screenshot("05-widget-direct-two-hosts")
    # Kill only the background process (not force-stop, which cancels pending intents).
    # The persisted journal is replayed whenever the app opens, even after restart.
    shell("am","kill","dev.cisey.fourseven.pilot")
    app();text("0/4" if original else "2/4",False);host()
    tap(day_status("TestHabit",expected)[0])
    for _ in range(12):
        if len(day_status("TestHabit",initial))==2:break
        time.sleep(.5)
    assert len(day_status("TestHabit",initial))==2
    host_foreground();app();text("1/4",False);host()
    print("PASS real tile taps update both widgets without activity launch and reconcile app state",flush=True)
    # Configure host 2 to one explicit selection, host 1 stays automatic 3.
    button("Configure widget 2");heading=text("Widget için alışkanlıklar")
    b=list(map(int,re.findall(r"\d+",heading.attrib["bounds"])))
    assert b[1]>=24,("configuration overlaps status bar",b)
    screenshot("06-config-safe-insets")
    button("Seçtiklerim");button("TestHabit");button("WidgetThird");visible_button("Mercan");button("Seçimi kaydet")
    assert_widget("WidgetSecond");assert_widget("TestHabit")
    wait_counts({"TestHabit":1,"WidgetThird":1,"WidgetSecond":2})
    screenshot("06-independent-coral")
    # Reopen widget 2 configuration: saved theme is checked, widget 1 remains default.
    button("Configure widget 2");text("Widget için alışkanlıklar")
    visible_text("Mercan");coral=find(lambda n:label(n)=="Mercan")
    assert coral.attrib.get("checked")=="true",coral.attrib
    button("Seçimi kaydet")
    button("Configure widget 1");text("Widget için alışkanlıklar")
    visible_text("Mercan");coral=find(lambda n:label(n)=="Mercan")
    assert coral.attrib.get("checked")=="false",coral.attrib
    button("Mercan");button("Seçimi kaydet")
    wait_counts({"TestHabit":1,"WidgetThird":1,"WidgetSecond":2})
    assert_widget("Pt");assert_widget("Pe");assert_widget("Ct")
    screenshot("06-coral-three-rows-320")
    print("PASS per-widget coral theme persistence and isolation",flush=True)
    # Verify the decorative ImageView bitmaps inflated by the actual host, not a mocked view.
    shell("am","force-stop","dev.cisey.fourseven.widgettest")
    shell("am","start","-W","-n",HOST,"--ez","verifyProgress","true")
    for _ in range(10):
        log=adb("logcat","-d","-s","FourSevenProgress:I")
        if "PASS actual widget progress bitmaps:" in log or "FAIL actual widget progress" in log:break
        time.sleep(.5)
    assert "PASS actual widget progress bitmaps:" in log and "FAIL actual widget progress" not in log,log
    print("PASS actual AppWidgetHost inflated empty and partial goal progress bitmaps",flush=True)

    # Actual host in a wider device viewport; restore original override precisely.
    size=shell("wm","size")
    override=re.search(r"Override size: (\d+x\d+)",size)
    host_width(390,780);assert_widget("WidgetThird");screenshot("07-coral-three-rows-390")
    shell("wm","size",override.group(1) if override else "reset");time.sleep(1);host()
    print("PASS actual 320/390 AppWidgetHost three rows and independent single selection",flush=True)
    # Tap selected widget row, no marking; row-specific focus.
    tap(assert_widget("WidgetSecond"));text("WidgetSecond",False);text("0/4",False)
    screenshot("08-widget-tap-app")
    print("PASS widget row tap opens authoritative app without marking",flush=True)
    tap(find(lambda n:"WidgetSecond alışkanlığını düzenle" in label(n)))
    text("Alışkanlığı düzenle")
    if "mInputShown=true" in shell("dumpsys","input_method"):
        back()
        if not has("Alışkanlığı düzenle"):tap(find(lambda n:"WidgetSecond alışkanlığını düzenle" in label(n)))
    visible_button("Arşivle")
    tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
    host();assert_widget("Alışkanlık seç veya ekle");assert_widget("TestHabit");assert_widget("WidgetThird")
    assert row_count("WidgetSecond")==0
    screenshot("09-archived-two-rows")
    print("PASS archived explicit selection unavailable; automatic two rows remain",flush=True)
    # Keep one widget mark pending while moving exactly one calendar day forward,
    # with the main app stopped in the background. The two time zones differ by
    # 24 hours; no wall-clock modification or real phone is involved.
    old=shell("getprop","persist.sys.timezone").strip()
    try:
        shell("cmd","alarm","set-timezone","Pacific/Honolulu")
        app();text("TestHabit",False);host()
        before=shell("date","+%F").strip()
        assert_widget("Son görünüm: "+before[8:10]+"."+before[5:7])
        current=day_status("TestHabit","tamamlandı")
        if current:
            tap(current[0])
            find(lambda n: n.attrib.get("content-desc","").startswith("TestHabit,") and ", bugün" in n.attrib.get("content-desc","") and n.attrib.get("content-desc","").endswith("işaretlenmedi"))
        tap(day_status("TestHabit","işaretlenmedi")[0])
        for _ in range(12):
            if len(day_status("TestHabit","tamamlandı"))==1:break
            time.sleep(.5)
        assert len(day_status("TestHabit","tamamlandı"))==1
        host_foreground()
        shell("am","kill","dev.cisey.fourseven.pilot")
        shell("cmd","alarm","set-timezone","Pacific/Kiritimati")
        after=shell("date","+%F").strip()
        from datetime import date
        assert (date.fromisoformat(after)-date.fromisoformat(before)).days==1
        assert_widget("Son görünüm: "+after[8:10]+"."+after[5:7])
        assert row_count("TestHabit")==1 and row_count("WidgetThird")==1
        assert len(day_status("TestHabit","işaretlenmedi"))==1
        if date.fromisoformat(before).weekday()!=6:
            yesterday=[v for v in dump().iter("node") if v.attrib.get("content-desc","").startswith("TestHabit,")
                      and ", bugün" not in v.attrib.get("content-desc","") and v.attrib.get("content-desc","").endswith("tamamlandı")]
            assert yesterday,"A pending mark from yesterday disappeared"
        host_foreground()
        screenshot("10-widget-date-rollover-without-app")
        tap(day_status("TestHabit","işaretlenmedi")[0])
        for _ in range(12):
            if len(day_status("TestHabit","tamamlandı"))==1:break
            time.sleep(.5)
        assert len(day_status("TestHabit","tamamlandı"))==1
        host_foreground()
        app();text("TestHabit",False);host()
        assert len(day_status("TestHabit","tamamlandı"))==1
        screenshot("11-widget-rollover-and-journal-reconciled")
        print("PASS date/offset rollover without opening app; current-day tap and journal replay preserved",flush=True)
    finally:
        if old:shell("cmd","alarm","set-timezone",old)
finally:
    try:screenshot("widget-last")
    except Exception:pass
    Path("android/smoke-artifacts/widget-logcat.txt").write_text(adb("logcat","-d","-t","500"))
