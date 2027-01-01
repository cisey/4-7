"""ADB acceptance on a disposable, offline-capable emulator; never user data."""
import json
from datetime import date,timedelta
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
                bounds=list(map(int,re.findall(r"-?\d+",n.attrib.get("bounds",""))))
                visible=len(bounds)==4 and bounds[2]>bounds[0] and bounds[3]>bounds[1]
                if visible and predicate(n):return n
        except Exception:pass
        time.sleep(.5)
    raise AssertionError("UI element not found")
def text(value,exact=True,timeout=30):return find(lambda n:label(n)==value if exact else value in label(n),timeout)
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
    text("Alışkanlık ekle")
    # The application itself focuses the required name input; tapping the
    # first accessible field while the keyboard shrinks the viewport can select
    # the optional note instead. Type into the already focused field.
    shell("input","text",name)
    back()
    button("Kaydet")
    visible_text(name)
    assert not has("Alışkanlık ekle"),"Editor did not close after saving name"
def has(value): return any(value in label(n) for n in dump().iter("node"))
def scroll_down():
    width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
    shell("input","swipe",str(width//2),str(int(height*.8)),str(width//2),str(int(height*.25)),"500")
def visible_button(value):
    for _ in range(5):
        try:tap(text(value,timeout=8));return
        except AssertionError:scroll_down()
    raise AssertionError("Missing button "+value)
def visible_text(value):
    for _ in range(5):
        try:return text(value,False,timeout=3)
        except AssertionError:scroll_down()
    raise AssertionError("Missing visible text "+value)
def run():
    try:
        # No network access; system services remain available locally.
        shell("svc","wifi","disable");shell("svc","data","disable")
        launch();empty();screenshot("01-empty");print("PASS actual offline launch",flush=True)
        add("TestHabit");text("0/4",False);screenshot("02-habit")
        for mode,previous,next_label in [("Haftalık","Önceki hafta","Sonraki hafta"),("Aylık","Önceki ay","Sonraki ay"),("Yıllık","Önceki yıl","Sonraki yıl")]:
            button(mode);button(previous)
            today=date.fromisoformat(shell("date","+%F").strip());first=today-timedelta(days=today.weekday())
            if (mode=="Aylık" and first.month!=today.month) or (mode=="Yıllık" and first.year!=today.year):text("TestHabit",False)
            else:text("Bu dönemde kayıt yok")
            button("Bugün");text("TestHabit",False);button(next_label);text("Bu dönemde kayıt yok")
            button(previous);text("TestHabit",False)
        button("Haftalık");text("0/4",False)
        print("PASS actual first-habit both arrows, past/future empty periods and return in all three views",flush=True)
        # Day buttons have precise aria-labels, choose an enabled date.
        day=find(lambda n:"TestHabit" in label(n) and "işaretlenmedi" in label(n) and n.attrib.get("enabled")=="true")
        tap(day);text("1/4",False);print("PASS habit creation and completion",flush=True)
        shell("am","force-stop",PACKAGE);launch();text("TestHabit",False);text("1/4",False);print("PASS force-stop persistence",flush=True)
        # System back dismisses the editor rather than exiting.
        button("+ Alışkanlık");text("Alışkanlık ekle");back()
        if has("Alışkanlık ekle"):back()
        text("TestHabit",False)
        button("TestHabit alışkanlığını düzenle")
        text("Alışkanlığı düzenle")
        if "mInputShown=true" in shell("dumpsys","input_method"):
            back()
            if not has("Alışkanlığı düzenle"):button("TestHabit alışkanlığını düzenle")
        visible_button("Bu haftayı duraklat")
        tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
        text("Bu haftayı sürdür")
        visible_button("Vazgeç");text("Ⅱ Duraklatıldı");text("1/4",False)
        shell("am","force-stop",PACKAGE);launch();text("Ⅱ Duraklatıldı")
        button("TestHabit alışkanlığını düzenle");text("Alışkanlığı düzenle")
        if "mInputShown=true" in shell("dumpsys","input_method"):
            back()
            if not has("Alışkanlığı düzenle"):button("TestHabit alışkanlığını düzenle")
        visible_button("Bu haftayı sürdür")
        tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
        text("Bu haftayı duraklat");visible_button("Vazgeç");text("1/4",False)
        print("PASS actual pause/resume, mark preserved, restart persistence",flush=True)
        visible_button("Ayarlar ve yedek")
        visible_text("Hafta ayarı")
        visible_text("Yedekleme")
        assert not has("Yöntem: Burak Tamaç")
        screenshot("showcase-backup-settings")
        visible_button("Yedeği kaydet")
        # System file picker should list the suggested filename and save button.
        save=find(lambda n:label(n).strip().lower()=="save")
        tap(save);time.sleep(2)
        listing=shell("ls","/sdcard/Download")
        backups=[n for n in listing.splitlines() if n.startswith("4-7-yedek-") and n.endswith(".json")]
        assert backups,listing
        filename=backups[-1]
        data=json.loads(shell("cat","/sdcard/Download/"+filename))
        assert data["version"]==2 and data["habits"][0]["name"]=="TestHabit" and len(data["habits"][0]["days"])==1,data
        assert data["habits"][0]["pauses"]==[]
        stamp=label(visible_text("Son yedek:"))
        visible_text("0.7.12-pilot")
        assert "Henüz alınmadı" not in stamp,stamp
        screenshot("00-backup-timestamp")
        print("PASS real SAF export and successful backup timestamp",flush=True)
        add("SecondHabit");text("SecondHabit",False)
        # Settings may be open or closed after rebuild; expand only if needed.
        if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
        visible_button("Yedekten yükle")
        # DocumentsUI may restore the last folder or start in Recent. Select the
        # actual exported file, navigating to Downloads if necessary.
        try:
            selected=find(lambda n:n.attrib.get("text","")==filename,8)
        except AssertionError:
            tap(find(lambda n:"Show roots" in label(n) or "Open navigation drawer" in label(n),8))
            button("Downloads")
            selected=find(lambda n:n.attrib.get("text","")==filename)
        # Tap the actual filename row, not DocumentsUI's separate Preview icon.
        tap(selected)
        tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
        print("PASS real SAF document selected and confirmation accepted",flush=True)
        text("Yedek doğrulandı ve yüklendi.")
        assert not has("SecondHabit")
        text("TestHabit",False);text("1/4",False)
        print("PASS real SAF import restored exact prior habit and marked day",flush=True)
        screenshot("03-restored")
        # Cancel only after DocumentsUI has actually opened. Back before the
        # asynchronous activity launch can reach the habit screen instead.
        if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
        visible_button("Yedekten yükle")
        find(lambda n:n.attrib.get("package","").endswith("documentsui"))
        back()
        find(lambda n:n.attrib.get("package","")==PACKAGE and n.attrib.get("class")=="android.webkit.WebView")
        width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
        shell("input","swipe",str(width//2),str(int(height*.3)),str(width//2),str(int(height*.85)),"500")
        text("TestHabit",False);text("1/4",False)
        assert not has("SecondHabit")
        screenshot("04-cancelled")
        # Restore and cancel must leave the last actual export timestamp intact.
        if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
        assert label(visible_text("Son yedek:"))==stamp
        # Cancel the native SAVE picker too; no successful export callback.
        visible_button("Yedeği kaydet")
        find(lambda n:n.attrib.get("package","").endswith("documentsui"))
        back()
        find(lambda n:n.attrib.get("package","")==PACKAGE and n.attrib.get("class")=="android.webkit.WebView")
        if not has("Yedekten yükle"):visible_button("Ayarlar ve yedek")
        assert label(visible_text("Son yedek:"))==stamp
        print("PASS actual export/restore/cancel timestamp retained",flush=True)
        shell("input","swipe",str(width//2),str(int(height*.3)),str(width//2),str(int(height*.85)),"500")
        print("PASS APK launch offline, add, mark day, restart persistence, system Back, actual SAF export/import and cancellation")
    finally:
        try:
            screenshot("last")
            (OUT/"last.xml").write_text(ET.tostring(dump(),encoding="unicode"))
        except Exception:pass
        (OUT/"logcat.txt").write_text(adb("logcat","-d","-t","500"))

if __name__=="__main__":run()
