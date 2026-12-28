"""ADB acceptance on a disposable, offline-capable emulator; never user data."""
import json
import pathlib
import re
import subprocess
import time
import xml.etree.ElementTree as ET

PACKAGE="dev.cisey.fourseven.pilot"
ACTIVITY=PACKAGE+"/.MainActivity"
OUT=pathlib.Path("android/smoke-artifacts")
OUT.mkdir(exist_ok=True)

def adb(*args):
    return subprocess.check_output(["adb",*args],text=True,timeout=30)
def shell(*args): return adb("shell",*args)
def dump():
    shell("uiautomator","dump","/sdcard/window.xml")
    return ET.fromstring(adb("exec-out","cat","/sdcard/window.xml"))
def label(n):return n.attrib.get("text","") or n.attrib.get("content-desc","")
def find(predicate,timeout=30):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            nodes=list(dump().iter("node"))
            for n in nodes:
                if predicate(n):return n
        except Exception:pass
        time.sleep(.5)
    raise AssertionError("UI element not found")
def text(value,exact=True):return find(lambda n:label(n)==value if exact else value in label(n))
def tap(n):
    bounds=list(map(int,re.findall(r"\d+",n.attrib["bounds"])))
    shell("input","tap",str((bounds[0]+bounds[2])//2),str((bounds[1]+bounds[3])//2))
def button(value,exact=True):tap(text(value,exact))
def screenshot(name):
    (OUT/(name+".png")).write_bytes(subprocess.check_output(["adb","exec-out","screencap","-p"]))
def back():shell("input","keyevent","4")
def empty():
    text("Henüz alışkanlık yok")
def launch():shell("am","start","-W","-n",ACTIVITY)
def add(name):
    button("+ Alışkanlık")
    tap(find(lambda n:n.attrib.get("class")=="android.widget.EditText"))
    shell("input","text",name)
    back()
    button("Kaydet")
    text(name)
def has(value): return any(value in label(n) for n in dump().iter("node"))
def scroll_down(): shell("input","swipe","300","950","300","250","500")
def visible_button(value):
    for _ in range(5):
        try:button(value);return
        except AssertionError:scroll_down()
    raise AssertionError("Missing button "+value)
try:
    # No network access; system services remain available locally.
    shell("svc","wifi","disable");shell("svc","data","disable")
    launch();empty();screenshot("01-empty")
    add("TestHabit");text("0/4");screenshot("02-habit")
    # Day buttons have precise aria-labels, choose an enabled date.
    day=find(lambda n:"TestHabit" in n.attrib.get("content-desc","") and "işaretlenmedi" in n.attrib.get("content-desc","") and n.attrib.get("enabled")=="true")
    tap(day);text("1/4")
    shell("am","force-stop",PACKAGE);launch();text("TestHabit");text("1/4")
    # System back dismisses the editor rather than exiting.
    button("+ Alışkanlık");text("Alışkanlık ekle");back()
    if has("Alışkanlık ekle"):back()
    text("TestHabit")
    visible_button("Ayarlar ve yedek")
    visible_button("Yedeği kaydet")
    # System file picker should list the suggested filename and save button.
    save=find(lambda n:label(n).strip().lower()=="save")
    tap(save);time.sleep(2)
    listing=shell("ls","/sdcard/Download")
    backups=[n for n in listing.splitlines() if n.startswith("4-7-yedek-") and n.endswith(".json")]
    assert backups,listing
    filename=backups[-1]
    data=json.loads(shell("cat","/sdcard/Download/"+filename))
    assert data["version"]==1 and data["habits"][0]["name"]=="TestHabit" and len(data["habits"][0]["days"])==1,data
    add("SecondHabit");text("SecondHabit")
    # Settings may be open or closed after rebuild; expand only if needed.
    if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
    visible_button("Yedekten yükle")
    tap(find(lambda n:filename in label(n) or filename[:-5] in label(n)))
    tap(find(lambda n:label(n).strip().lower()=="ok"))
    text("Yedek doğrulandı ve yüklendi.")
    assert not has("SecondHabit")
    text("TestHabit");text("1/4")
    # Cancel a subsequent picker; persistent data remains.
    if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
    visible_button("Yedekten yükle");back();text("TestHabit");text("1/4")
    screenshot("03-restored")
    print("PASS APK launch offline, add, mark day, restart persistence, system Back, actual SAF export/import and cancellation")
finally:
    try:
        screenshot("last")
        (OUT/"last.xml").write_text(ET.tostring(dump(),encoding="unicode"))
    except Exception:pass
    (OUT/"logcat.txt").write_text(adb("logcat","-d","-t","500"))
