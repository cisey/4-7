"""Actual 320/390 Android compact weekly matrix and widget visual acceptance."""
from datetime import date,timedelta
import json,pathlib,re,time
from smoke import adb,shell,button,find,label,tap,text,has,visible_button,screenshot,dump

APP="dev.cisey.fourseven.pilot/.MainActivity"
HOST="dev.cisey.fourseven.widgettest/.WidgetHostActivity"
def app():shell("am","start","-W","-n",APP)
def host(height=None):
    shell("am","force-stop","dev.cisey.fourseven.widgettest")
    args=["am","start","-W","-n",HOST]
    if height:args+=["--ei","hostHeightDp",str(height)]
    shell(*args)
def top():
    width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
    for _ in range(2):shell("input","swipe",str(width//2),str(int(height*.25)),str(width//2),str(int(height*.85)),"400")
def restore(name,labels):
    today=date.fromisoformat(shell("date","+%F").strip())
    start=today-timedelta(days=today.weekday())
    created=start-timedelta(days=14)
    fixture={"version":2,"weekStart":1,"habits":[{"id":"matrix"+str(i),"name":n,"note":"15 dakika","created":created.isoformat(),"archived":False,
       "targets":[{"from":created.isoformat(),"target":4}],"days":[today.isoformat()] if i==0 else [],
       "pauses":[(start+timedelta(days=3)).isoformat()] if i==1 else []} for i,n in enumerate(labels)]}
    path=pathlib.Path("android/build/"+name+".json");path.write_text(json.dumps(fixture,ensure_ascii=False))
    adb("push",str(path),"/sdcard/Download/"+path.name)
    app()
    if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
    visible_button("Yedekten yükle");tap(find(lambda n:n.attrib.get("text","")==path.name))
    tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
    # The restore notice can be above the viewport when settings are scrolled.
    # Verify the actual restored habit rows, not an offscreen notification.
    time.sleep(.5);top()
    for n in labels:row_visible(n)
def row_visible(name):
    return find(lambda n:name+" alışkanlığını düzenle" in label(n),timeout=15)
def widget_visible(name):
    return find(lambda n:n.attrib.get("text","")==name or name in n.attrib.get("content-desc",""),timeout=15)
def all_rows(labels):
    for name in labels:row_visible(name)
    # Every selected day target is visible; XML bounds represent CSS pixels at mdpi.
    nodes=[n for n in dump().iter("node") if " · " in label(n) and any(label(n).startswith(name+" · ") for name in labels)]
    visible=[]
    for n in nodes:
        b=list(map(int,re.findall(r"-?\d+",n.attrib.get("bounds",""))))
        if len(b)==4 and b[2]>b[0] and b[3]>b[1]:visible.append(b)
    assert len(visible)==21,("visible day targets",len(visible))
    assert all(b[2]-b[0]>=44 and b[3]-b[1]>=44 for b in visible),visible
def theme(dark):
    if has("Koyu temaya geç") and dark:button("Koyu temaya geç")
    elif has("Açık temaya geç") and not dark:button("Açık temaya geç")
def shot_pair(width,labels,dark):
    app();top();theme(dark);all_rows(labels)
    screenshot(f"matrix-{width}-{'dark' if dark else 'light'}")
    host()
    for n in labels:widget_visible(n)
    screenshot(f"widget-{width}-{'dark' if dark else 'light'}")
try:
    labels=["Kitap okuma alışkanlığı","Her gün Arapça kelime çalış","Akşam yürüyüşü ve esneme"]
    restore("matrix-long",labels)
    # A real direct mark toggles the current day of the third habit, then leaves
    # the underlying data available when details are opened.
    tap(find(lambda n:labels[2]+" · " in label(n) and "işaretlenmedi" in label(n) and n.attrib.get("enabled")=="true"))
    text("1/4",False);tap(row_visible(labels[2]));text("Alışkanlığı düzenle");text("3 gün kaldı",False)
    visible_button("Vazgeç");top()
    shot_pair(320,labels,False);shot_pair(320,labels,True)
    size=shell("wm","size");override=re.search(r"Override size: (\d+x\d+)",size)
    shell("wm","size","390x780");time.sleep(1)
    shot_pair(390,labels,True);shot_pair(390,labels,False)
    shell("wm","size",override.group(1) if override else "reset");time.sleep(1)
    # Short labels use the narrower name column; all three remain visible.
    restore("matrix-short",["1","2","3"]);host()
    for n in ["1","2","3"]:find(lambda node:node.attrib.get("text","")==n,timeout=15)
    screenshot("widget-short-320")
    # Deliberately too-short host discloses limited rows instead of clipping.
    host(112);find(lambda n:"+2" in label(n) or "2 alışkanlık daha" in n.attrib.get("content-desc",""))
    screenshot("widget-limited")
    host();app();theme(False)
    print("PASS actual compact matrix 3 long names and all 21 touch targets at 320/390 both themes; widget 3 rows both themes, short names and explicit limited host",flush=True)
finally:
    try:screenshot("compact-last")
    except Exception:pass
