"""Real Android usage regressions from physical handset feedback; disposable fixture only."""
from datetime import date,timedelta
import json,pathlib,time,re
from smoke import adb,shell,button,find,label,tap,text,has,visible_button,visible_text,screenshot,dump
from compact_helpers import app,host,top

names=["KitapOkuma","Arapca","Ingilizce","Egzersiz","Yuruyus"]
WEEKDAYS=["Pazartesi","Sal\u0131","Çar\u015famba","Per\u015fembe","Cuma","Cumartesi","Pazar"]

def habit_cell(name,day):
    # Full Android accessibility label identifies the exact habit and calendar day.
    return find(lambda n:label(n).startswith(name+" ") and WEEKDAYS[day.weekday()] in label(n) and str(day.day)+" " in label(n),timeout=12)

def resume_grid(name,day):
    """Resume the app without swiping over edit/day controls.
    Fail explicitly if resume opens a modal; do not silently dismiss it.
    Only scroll the non-interactive outer margin if the requested row is offscreen.
    """
    app()
    find(lambda n:n.attrib.get("package","")=="dev.cisey.fourseven.pilot" and n.attrib.get("class","")=="android.webkit.WebView")
    def no_modal(stage):
        nodes=[label(n) for n in dump().iter("node")]
        if "Alışkanlığı düzenle" in nodes or "Alışkanlık ekle" in nodes:
            screenshot("unexpected-resume-editor-"+stage)
            raise AssertionError("Unexpected editor "+stage)
    no_modal("before-scroll")
    def cell(n):
        return label(n).startswith(name+" ") and WEEKDAYS[day.weekday()] in label(n) and str(day.day)+" " in label(n)
    for attempt in range(4):
        try:
            find(cell,timeout=3)
        except AssertionError:
            if attempt==3:raise
            # page padding is at least 4 CSS px; the 2px margin is outside
            # habit/edit/day controls. Use a vertical gesture only.
            width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
            shell("input","swipe","2",str(int(height*.25)),"2",str(int(height*.85)),"400")
            no_modal("after-margin-scroll-"+str(attempt))
        else:
            no_modal("grid-visible")
            print("PASS explicit app resume grid; margin swipes="+str(attempt),flush=True)
            return

def host_habit(name):
    return find(lambda n:n.attrib.get("text","")==name,timeout=12)

def host_has(name):
    return any(n.attrib.get("text","")==name and n.attrib.get("bounds")!="[0,0][0,0]" for n in dump().iter("node"))

def more(n):
    return find(lambda e:"+"+str(n) in e.attrib.get("text","") and "al\u0131\u015fkanl\u0131k daha" in e.attrib.get("content-desc",""),timeout=12)

def choose_select(field,choice):
    # WebView exposes the associated label or Spinner control rather than
    # selected text on some Android versions. Use the real form control,
    # then the native option popup; fallback is relative to visible label bounds.
    by_id={"Hedef ne zaman değişsin?":"target-scope","Haftada kaç gün?":"habit-target"}
    def bounds(n):return list(map(int,re.findall(r"-?\d+",n.attrib.get("bounds",""))))
    def visible(n):
        x=bounds(n);return len(x)==4 and x[2]>x[0] and x[3]>x[1]
    nodes=[n for n in dump().iter("node") if visible(n)]
    control=next((n for n in nodes if n.attrib.get("resource-id","").split('/')[-1]==by_id[field] and n.attrib.get("clickable")=="true"),None)
    if control is None:
        spinners=sorted((n for n in nodes if n.attrib.get("class")=="android.widget.Spinner" and n.attrib.get("enabled")=="true"),key=lambda n:bounds(n)[1])
        if len(spinners)==2:control=spinners[0 if by_id[field]=="target-scope" else 1]
        else:control=next((n for n in spinners if field in label(n)),None)
    if control is not None:tap(control)
    else:
        density=int(re.findall(r"(\d+)",shell("wm","density"))[-1])/160
        width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
        anchor=next((n for n in nodes if label(n).strip()==field),None)
        if anchor is not None:y=bounds(anchor)[3]+round(32*density)
        else:
            # Real API35 screenshot: both controls precede this visible hint.
            hint=visible_text("Hedefin geçerli olacağı hafta:");y=bounds(hint)[1]-round((103 if by_id[field]=="target-scope" else 29)*density)
        shell("input","tap",str(width//2),str(max(25,min(height-25,y))))
    tap(find(lambda n:label(n).strip()==choice and n.attrib.get("enabled")=="true"))

def save_editor():
    visible_button("Kaydet")
    for _ in range(10):
        if not has("Alışkanlığı düzenle"):return
        time.sleep(.3)
    raise AssertionError("Target editor did not close")

try:
    today=date.fromisoformat(shell("date","+%F").strip())
    yesterday=today-timedelta(days=1)
    # Monday setup: choose Sunday-start so yesterday is still in the first target week.
    week_start=0 if today.weekday()==0 else 1
    start=today-timedelta(days=(today.weekday()+1-week_start)%7)
    older=start-timedelta(days=14)
    fixture={"version":2,"weekStart":week_start,"habits":[{"id":"usage"+str(i),"name":name,"note":"","created":(today if i==0 else older).isoformat(),"archived":False,"targets":[{"from":(start if i==0 else older).isoformat(),"target":4}],"days":[],"pauses":[]} for i,name in enumerate(names)]}
    file=pathlib.Path("android/build/usage-five.json");file.write_text(json.dumps(fixture))
    adb("push",str(file),"/sdcard/Download/"+file.name)
    app();top()
    if not has("Yedekten y\u00fckle"):visible_button("Ayarlar ve yedek")
    visible_button("Yedekten y\u00fckle");tap(find(lambda n:n.attrib.get("text","")==file.name))
    tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
    top();text(names[0],False)
    cell=habit_cell(names[0],yesterday);assert cell.attrib.get("enabled")=="true",cell.attrib
    tap(cell);assert "tamamland\u0131" in label(habit_cell(names[0],yesterday))
    text("1/4",False)
    # A future day in this week is never clickable, even after a historical edit.
    tomorrow=today+timedelta(days=1)
    if tomorrow<=start+timedelta(days=6):assert habit_cell(names[0],tomorrow).attrib.get("enabled")=="false"
    screenshot("usage-yesterday-mark")
    tap(habit_cell(names[0],yesterday));assert "i\u015faretlenmedi" in label(habit_cell(names[0],yesterday))
    tap(habit_cell(names[0],yesterday));assert "tamamland\u0131" in label(habit_cell(names[0],yesterday))
    # Existing habit: correct an older week, then return to today. New habit remains absent before start.
    button("\u00d6nceki hafta");assert not has(names[0]);past=start-timedelta(days=1)
    cell=habit_cell(names[1],past);assert cell.attrib.get("enabled")=="true";tap(cell)
    assert "tamamland\u0131" in label(habit_cell(names[1],past))
    button("Bug\u00fcn");assert "tamamland\u0131" in label(habit_cell(names[0],yesterday))
    shell("am","force-stop","dev.cisey.fourseven.pilot");app();top();assert "tamamland\u0131" in label(habit_cell(names[0],yesterday))
    button("Ayl\u0131k")
    if yesterday.month!=today.month or yesterday.year!=today.year:button("\u00d6nceki ay")
    text("1 g\u00fcn",False);button("Haftal\u0131k")
    print("PASS actual first-week forgotten yesterday, undo, correction of older week, future lock, month projection, restart",flush=True)
    # Exact real-phone regression: current goal 4→6, then explicitly plan 5
    # from next week. Older tracked week remains 1/4 and marks unchanged.
    tap(find(lambda n:names[1]+" alışkanlığını düzenle" in label(n)))
    text("Alışkanlığı düzenle")
    choose_select("Haftada kaç gün?","6 gün")
    screenshot("usage-current-goal-editor")
    save_editor();text("0/6",False)
    top();button("Önceki hafta");assert "tamamlandı" in label(habit_cell(names[1],past));text("1/4",False)
    button("Bugün");text("0/6",False)
    tap(find(lambda n:names[1]+" alışkanlığını düzenle" in label(n)))
    choose_select("Hedef ne zaman değişsin?","Gelecek haftadan itibaren")
    choose_select("Haftada kaç gün?","5 gün")
    screenshot("usage-next-goal-editor")
    save_editor();text("0/6",False)
    top();tap(find(lambda n:names[1]+" alışkanlığını düzenle" in label(n)))
    text("Gelecek hafta: 5/7",False);visible_button("Vazgeç");top()
    print("PASS actual Android target scope current 4→6, explicit next 5, old 1/4 and marks preserved",flush=True)
    # Same first widget ID is reused by the host when size options change.
    host(156);host_habit(names[0]);more(2);assert not host_has(names[4]);screenshot("usage-auto-small")
    host(256)
    for name in names:host_habit(name)
    text("0/6");assert not any("+2" in label(n) for n in dump().iter("node"));screenshot("usage-auto-expanded-five")
    print("PASS actual widget immediately reflects edited current target 0/6",flush=True)
    # Explicitly select all five (old CheckBox implementation stopped at three).
    button("Configure widget 1");text("Widget i\u00e7in al\u0131\u015fkanl\u0131klar")
    button("Seçtiklerim")
    for name in names:
        visible_text(name)
        assert find(lambda n:label(n)==name and n.attrib.get("class")=="android.widget.CheckBox").attrib.get("checked")=="true"
    screenshot("usage-config-five-selected")
    visible_button("Se\u00e7imi kaydet")
    for name in names:host_habit(name)
    screenshot("usage-explicit-expanded-five")
    host(112);host_habit(names[0]);more(4);assert not host_has(names[4]);screenshot("usage-explicit-small")
    host(256)
    for name in names:host_habit(name)
    screenshot("usage-explicit-reexpanded-five")
    print("PASS actual widget auto and explicit five habits, shrink +4, re-expand preserves selection",flush=True)
    # The real phone reported upright rectangles even with unused row height.
    # Test actual AppWidgetHost geometry in all three row counts and both normal
    # themes plus coral. Keep the full row PendingIntent tap area unchanged.
    app();top()
    if has("Açık temaya geç"):button("Açık temaya geç")
    host(256);button("Configure widget 1");text("Widget için alışkanlıklar")
    button("Tüm aktif");visible_button("Uygulamaya göre");button("Seçimi kaydet")
    old_size=shell("wm","size")
    override=re.search(r"Override size: (\d+x\d+)",old_size)
    def tile_case(width,height,rows,theme_name):
        adb("logcat","-c")
        host(height,verify_tiles=True)
        for name in names[:rows]:host_habit(name)
        if rows<len(names):
            more(len(names)-rows)
            assert not host_has(names[rows])
        else:
            assert not any("+2" in label(n) or "+1" in label(n) for n in dump().iter("node"))
        for _ in range(12):
            log=adb("logcat","-d","-s","FourSevenTiles:I")
            if "PASS actual compact day tiles:" in log or "FAIL actual compact day tiles" in log:break
            time.sleep(.5)
        assert "PASS actual compact day tiles:" in log and "FAIL actual compact day tiles" not in log,log
        screenshot(f"widget-tiles-{width}-{rows}-{theme_name}")
        print(f"PASS actual {width}px {rows}-row {theme_name} compact tiles",flush=True)
    try:
        for width in (320,390):
            shell("wm","size",f"{width}x780");time.sleep(1)
            for dark in (False,True):
                app();top()
                if dark and has("Koyu temaya geç"):button("Koyu temaya geç")
                elif not dark and has("Açık temaya geç"):button("Açık temaya geç")
                for height,rows in ((156,3),(206,4),(256,5)):
                    tile_case(width,height,rows,"dark" if dark else "light")
                # Same real tile action also works in the standard light/dark themes.
                def ordinary_today(status):
                    return find(lambda v:v.attrib.get("content-desc","").startswith(names[0]+",")
                        and ", bugün" in v.attrib.get("content-desc","") and v.attrib.get("content-desc","").endswith(status))
                for old,new,counter in (("işaretlenmedi","tamamlandı","2/4"),("tamamlandı","işaretlenmedi","1/4")):
                    tile=ordinary_today(old);tap(tile);ordinary_today(new);text(counter,False)
                    resumed=[line for line in shell("dumpsys","activity","activities").splitlines()
                             if "mResumedActivity" in line or "topResumedActivity" in line]
                    assert any("dev.cisey.fourseven.widgettest" in line for line in resumed),resumed
                app();top();assert "işaretlenmedi" in label(habit_cell(names[0],today))
                print(f"PASS actual {width}px {'dark' if dark else 'light'} direct widget toggle/undo",flush=True)
            host(256);button("Configure widget 1");text("Widget için alışkanlıklar")
            button("Tüm aktif");visible_button("Mercan");button("Seçimi kaydet")
            for height,rows in ((156,3),(206,4),(256,5)):
                tile_case(width,height,rows,"coral")
            # Direct check/uncheck on the actual foreground widget host. The main
            # app stays behind it; future tiles consume taps without opening it.
            weekday=["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"]
            def tile_node(name,day,status=None):
                prefix=name+", "+weekday[day.weekday()]
                return find(lambda v:v.attrib.get("content-desc","").startswith(prefix) and
                    (status is None or v.attrib.get("content-desc","").endswith(status)),timeout=12)
            def foreground_host():
                resumed=[line for line in shell("dumpsys","activity","activities").splitlines()
                         if "mResumedActivity" in line or "topResumedActivity" in line]
                assert any("dev.cisey.fourseven.widgettest" in line for line in resumed),resumed
            def change(name,day,old,new,counter):
                node=tile_node(name,day,old);assert node.attrib.get("clickable")=="true",node.attrib
                tap(node);tile_node(name,day,new);text(counter,False);foreground_host()
            # Today and yesterday on the first habit, another independent row,
            # and a future date that must neither toggle nor open the app.
            change(names[0],today,"işaretlenmedi","tamamlandı","2/4")
            screenshot(f"widget-direct-{width}-today")
            change(names[0],yesterday,"tamamlandı","işaretlenmedi","1/4")
            change(names[1],today,"işaretlenmedi","tamamlandı","1/6")
            if tomorrow<=start+timedelta(days=6):
                tap(tile_node(names[0],tomorrow,"henüz gelmedi"));time.sleep(.5)
                tile_node(names[0],tomorrow,"henüz gelmedi");text("1/4",False);foreground_host()
            screenshot(f"widget-direct-{width}-past-other-future")
            # Reconcile on resume, verify both changed marks, then restart the
            # app and confirm the authoritative state still contains them.
            resume_grid(names[0],today)
            assert "tamamlandı" in label(habit_cell(names[0],today))
            assert "işaretlenmedi" in label(habit_cell(names[0],yesterday))
            assert "tamamlandı" in label(habit_cell(names[1],today))
            shell("am","force-stop","dev.cisey.fourseven.pilot");resume_grid(names[0],today)
            assert "tamamlandı" in label(habit_cell(names[0],today))
            assert "tamamlandı" in label(habit_cell(names[1],today))
            # Restore test fixture via real widget clicks for the next width.
            host(256)
            change(names[0],today,"tamamlandı","işaretlenmedi","0/4")
            change(names[0],yesterday,"işaretlenmedi","tamamlandı","1/4")
            change(names[1],today,"tamamlandı","işaretlenmedi","0/6")
            resume_grid(names[0],yesterday)
            assert "tamamlandı" in label(habit_cell(names[0],yesterday))
            assert "işaretlenmedi" in label(habit_cell(names[0],today))
            assert "işaretlenmedi" in label(habit_cell(names[1],today))
            print(f"PASS actual {width}px today/past/other-row direct mark, future no-op, foreground host and persisted app marks",flush=True)
            host(256);button("Configure widget 1");text("Widget için alışkanlıklar")
            button("Tüm aktif");visible_button("Uygulamaya göre");button("Seçimi kaydet")
    finally:
        shell("wm","size",override.group(1) if override else "reset");time.sleep(1)
finally:
    try:
        screenshot("usage-last")
        import xml.etree.ElementTree as ET
        pathlib.Path("android/smoke-artifacts/usage-last.xml").write_text(ET.tostring(dump(),encoding="unicode"))
    except Exception:pass
