"""Actual native AppWidgetHost overflow acceptance, disposable emulator only."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,add,text,find,tap,screenshot,visible_text
APP="dev.cisey.fourseven.pilot"
HOST="dev.cisey.fourseven.widgettest"
assert shell("getprop","ro.kernel.qemu").strip()=="1" and "emulator-" in adb("devices")
def host(height,rows,hidden):
    shell("am","force-stop",HOST);adb("logcat","-c")
    shell("am","start","-W","-n",HOST+"/.WidgetHostActivity","--ei","hostHeightDp",str(height),
          "--ei","verifyOverflowRows",str(rows),"--ei","verifyOverflowHidden",str(hidden))
    for _ in range(20):
        log=adb("logcat","-d","-s","FourSevenOverflow:I")
        if "PASS actual bottom overflow" in log or "FAIL actual bottom overflow" in log:break
        time.sleep(.5)
    assert "PASS actual bottom overflow" in log and "FAIL actual bottom overflow" not in log,log
    screenshot("overflow-%d-%d"%(height,hidden))
try:
    shell("pm","clear",APP);shell("pm","clear",HOST)
    shell("appwidget","grantbind","--package",HOST,"--user","0")
    shell("am","start","-W","-n",APP+"/.MainActivity")
    for name in ("OverflowOne","OverflowTwo","OverflowThree","OverflowFour"):add(name)
    host(156,3,1)
    selector=lambda n:n.attrib.get("text") == "+1 ↓" and "1 alışkanlık daha" in n.attrib.get("content-desc","")
    tap(find(selector));visible_text("OverflowFour")
    host(86,1,3)
    host(200,4,0)
    print("PASS actual 3-row +1 bottom indicator opens app, one-row +3 and full 4-row no footer",flush=True)
finally:
    shell("pm","clear",APP);shell("pm","clear",HOST)
