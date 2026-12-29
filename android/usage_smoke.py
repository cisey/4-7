"""Real Android usage regressions from physical handset feedback; disposable fixture only."""
from datetime import date,timedelta
import json,pathlib,time
from smoke import adb,shell,button,find,label,tap,text,has,visible_button,visible_text,screenshot,dump
from compact_helpers import app,host,top

names=["KitapOkuma","Arapca","Ingilizce","Egzersiz","Yuruyus"]
WEEKDAYS=["Pazartesi","Sal\u0131","Çar\u015famba","Per\u015fembe","Cuma","Cumartesi","Pazar"]

def habit_cell(name,day):
    # Full Android accessibility label identifies the exact habit and calendar day.
    return find(lambda n:label(n).startswith(name+" ") and WEEKDAYS[day.weekday()] in label(n) and str(day.day)+" " in label(n),timeout=12)

def host_habit(name):
    return find(lambda n:n.attrib.get("text","")==name,timeout=12)

def host_has(name):
    return any(n.attrib.get("text","")==name and n.attrib.get("bounds")!="[0,0][0,0]" for n in dump().iter("node"))

def more(n):
    return find(lambda e:"+"+str(n) in e.attrib.get("text","") and "al\u0131\u015fkanl\u0131k daha" in e.attrib.get("content-desc",""),timeout=12)

def choose_select(current,choice):
    # WebView <select> opens the real Android option picker. Match the selected
    # option exactly, not editor detail phrases such as "4 gün kaldı".
    visible_button(current)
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
    visible_text("Bu haftadan itibaren")
    choose_select("4 gün","6 gün")
    screenshot("usage-current-goal-editor")
    save_editor();text("0/6",False)
    top();button("Önceki hafta");assert "tamamlandı" in label(habit_cell(names[1],past));text("1/4",False)
    button("Bugün");text("0/6",False)
    tap(find(lambda n:names[1]+" alışkanlığını düzenle" in label(n)))
    choose_select("Bu haftadan itibaren","Gelecek haftadan itibaren")
    choose_select("6 gün","5 gün")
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
    for name in names:visible_button(name)
    screenshot("usage-config-five-selected")
    visible_button("Se\u00e7imi kaydet")
    for name in names:host_habit(name)
    screenshot("usage-explicit-expanded-five")
    host(112);host_habit(names[0]);more(4);assert not host_has(names[4]);screenshot("usage-explicit-small")
    host(256)
    for name in names:host_habit(name)
    screenshot("usage-explicit-reexpanded-five")
    print("PASS actual widget auto and explicit five habits, shrink +4, re-expand preserves selection",flush=True)
finally:
    try:screenshot("usage-last")
    except Exception:pass
