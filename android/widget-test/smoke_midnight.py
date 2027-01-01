"""Disposable API35 emulator only: real idle midnight delivery and weekly rollover."""
import datetime as dt
import re
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,dump,text,find,tap,button,add,screenshot,OUT

APP="dev.cisey.fourseven.pilot"
HOST="dev.cisey.fourseven.widgettest"
ACTION=APP+".WIDGET_DAY_REFRESH"

assert shell("getprop","ro.kernel.qemu").strip()=="1","emulator required"
assert "emulator-" in adb("devices"),"emulator required"
old_tz=shell("getprop","persist.sys.timezone").strip()
old_auto=shell("settings","get","global","auto_time").strip()
old_auto_tz=shell("settings","get","global","auto_time_zone").strip()
old_epoch=int(shell("date","+%s"));old_mono=time.monotonic()

def set_time(epoch):
    shell("cmd","alarm","set-time",str(int(epoch*1000)))
    assert abs(int(shell("date","+%s"))-epoch)<15,"emulator clock not changed"

def host_foreground():
    resumed=shell("dumpsys","activity","activities")
    assert any(HOST in line for line in resumed.splitlines()
               if "mResumedActivity" in line or "topResumedActivity" in line)

def log():
    return adb("logcat","-d","-s","FourSevenWidget:I")

def alarm_evidence(name):
    value=shell("dumpsys","alarm")
    (OUT/(name+".txt")).write_text(value)
    return value

def wait_log(seconds,day):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        value=log()
        for line in value.splitlines():
            match=re.search(r"(Inexact widget day refresh delivered|Widget periodic refresh|Widget calendar event refresh) at=(\d+)",line)
            if match and int(match.group(2))>=day.timestamp()*1000:return value,match.group(1)
        time.sleep(3)
    raise AssertionError("No automatic day-refresh event after midnight while screen off; do not claim idle delivery")

def today_tile(name,status):
    return find(lambda n:n.get("content-desc","").startswith(name+",")
               and ", bugün" in n.get("content-desc","")
               and n.get("content-desc","").endswith(status))

try:
    # Isolated test is last in CI; clean only the two disposable APKs.
    shell("pm","clear",APP);shell("pm","clear",HOST)
    shell("appwidget","grantbind","--package",HOST,"--user","0")
    shell("settings","put","global","auto_time","0")
    shell("settings","put","global","auto_time_zone","0")
    shell("cmd","alarm","set-timezone","UTC")
    # Move to the next Sunday just before midnight. Monday rolls over the week.
    now=dt.datetime.fromtimestamp(old_epoch,dt.timezone.utc)
    sunday=(now+dt.timedelta(days=(6-now.weekday())%7)).replace(hour=23,minute=57,second=0,microsecond=0)
    if sunday.timestamp()<old_epoch:sunday+=dt.timedelta(days=7)
    midnight=sunday+dt.timedelta(minutes=3)
    set_time(sunday.timestamp())
    adb("logcat","-c")
    shell("am","start","-W","-n",APP+"/.MainActivity")
    add("MidnightHabit")
    shell("am","start","-W","-n",HOST+"/.WidgetHostActivity")
    find(lambda n:"Son görünüm: "+sunday.strftime("%d.%m") in n.get("content-desc",""))
    tap(today_tile("MidnightHabit","işaretlenmedi"))
    today_tile("MidnightHabit","tamamlandı")
    host_foreground();screenshot("midnight-before")
    assert ACTION in alarm_evidence("midnight-scheduled"),"scheduled refresh not in AlarmManager"
    assert "Inexact widget day refresh armed="+str(int(midnight.timestamp()*1000)) in log(),"wrong local day boundary"
    assert int(shell("date","+%s"))<midnight.timestamp()-10,"fixture setup passed midnight"
    # Kill only the cached process. Force-stop cancels Android alarms by design.
    shell("am","kill",APP);time.sleep(1)
    stopped=not any(line.split()[-1:]==[APP] for line in shell("ps","-A").splitlines())
    print("Provider background process absent before sleep:",stopped,flush=True)
    shell("input","keyevent","223");time.sleep(1)
    power=shell("dumpsys","power")
    (OUT/"midnight-screen-off.txt").write_text(power)
    assert re.search(r"mWakefulness=(?:Asleep|Dozing)|Display Power: state=OFF",power),power
    # No activity launch, tap, timezone changes or manual broadcast after this.
    actual,route=wait_log(480,midnight)
    (OUT/"midnight-delivery-log.txt").write_text(actual)
    assert int(shell("date","+%s"))>=midnight.timestamp()
    alarm_evidence("midnight-after-delivery")
    shell("input","keyevent","224");shell("input","keyevent","82")
    # Do NOT open the host/app again: the existing host must already be updated.
    find(lambda n:"Son görünüm: "+midnight.strftime("%d.%m") in n.get("content-desc",""))
    today_tile("MidnightHabit","işaretlenmedi")
    host_foreground();screenshot("midnight-after")
    # New week mark works; prior pending mark stays durable via the existing journal.
    tap(today_tile("MidnightHabit","işaretlenmedi"))
    today_tile("MidnightHabit","tamamlandı");host_foreground()
    screenshot("midnight-mark-new-day")
    print("PASS automatic screen-off day refresh, route="+route+"; new Monday shown without touching/opening app; current-day mark preserved",flush=True)
    if route!="Inexact widget day refresh delivered":
        print("Platform date/periodic fallback won the race; OS alarm registration verified, custom idle dispatch not proven in this run.",flush=True)
finally:
    # Only the disposable CI emulator clock/settings are restored.
    try:
        shell("input","keyevent","224");shell("input","keyevent","82")
        shell("am","force-stop",APP);shell("pm","clear",APP);shell("pm","clear",HOST)
        set_time(old_epoch+time.monotonic()-old_mono)
        if old_tz:shell("cmd","alarm","set-timezone",old_tz)
        for key,value in (("auto_time",old_auto),("auto_time_zone",old_auto_tz)):
            if value=="null":shell("settings","delete","global",key)
            else:shell("settings","put","global",key,value)
    except Exception as exc:
        print("Emulator cleanup:",exc,flush=True)
