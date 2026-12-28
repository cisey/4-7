"""Actual Android history view acceptance using a synthetic imported backup."""
from datetime import date,timedelta
import json,pathlib
from smoke import shell,adb,add,button,find,label,tap,text,has,visible_button,screenshot
PACKAGE="dev.cisey.fourseven.pilot/.MainActivity"
def top():
    width,height=map(int,__import__('re').findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
    for _ in range(2):shell("input","swipe",str(width//2),str(int(height*.25)),str(width//2),str(int(height*.85)),"400")
try:
    shell("am","start","-W","-n",PACKAGE);top()
    today=date.fromisoformat(shell("date","+%F").strip());created=date(today.year-1,1,1)
    created-=timedelta(days=created.weekday())
    prev_month=today.replace(day=1)-timedelta(days=1)
    current_week=today-timedelta(days=today.weekday())
    days=sorted({created.isoformat(),(created+timedelta(days=1)).isoformat(),prev_month.isoformat(),today.isoformat()})
    fixture={"version":1,"weekStart":1,"habits":[{"id":"history-fixture","name":"HistoryHabit","note":"","created":created.isoformat(),"archived":False,
      "targets":[{"from":created.isoformat(),"target":2},{"from":current_week.isoformat(),"target":4}],"days":days}]}
    path=pathlib.Path("android/build/history-fixture.json");path.write_text(json.dumps(fixture))
    adb("push",str(path),"/sdcard/Download/history-fixture.json")
    if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
    visible_button("Yedekten yükle")
    tap(find(lambda n:n.attrib.get("text","")=="history-fixture.json"))
    tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
    text("Yedek doğrulandı ve yüklendi.");top();text("HistoryHabit",False)
    button("Aylık");text("1 gün");screenshot("10-month-light")
    button("Önceki ay");text("Bugün");button("Bugün");text("1 gün")
    button("Yıllık");text("tamamlanan hafta",False);screenshot("11-year-light")
    button("Önceki yıl");text(str(today.year-1));button("Bugün");text(str(today.year))
    button("Koyu temaya geç");screenshot("12-year-dark")
    button("Aylık");screenshot("13-month-dark");button("Haftalık");text("HistoryHabit",False)
    shell("am","force-stop","dev.cisey.fourseven.pilot");shell("am","start","-W","-n",PACKAGE);text("HistoryHabit",False)
    print("PASS actual Android month/year navigation, both themes, read-only projection and restart persistence",flush=True)
finally:
    try:screenshot("history-last")
    except Exception:pass
