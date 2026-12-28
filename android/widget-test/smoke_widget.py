"""Actual platform AppWidgetHost acceptance (not a mock; not launcher-specific)."""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,dump,text,find,label,tap,button,add,has,screenshot,scroll_down,visible_button,back

HOST="dev.cisey.fourseven.widgettest/.WidgetHostActivity"
APP="dev.cisey.fourseven.pilot/.MainActivity"
def host():shell("am","start","-W","-n",HOST)
def app():shell("am","start","-W","-n",APP)
def assert_widget(label_text):
    return find(lambda n:label_text in label(n))
try:
    # Existing actual Android smoke fixture: one habit, 1/4 marked, restored.
    app();text("TestHabit")
    add("WidgetSecond")
    host();assert_widget("TestHabit");assert_widget("1/4")
    button("Configure widget 2");text("Widget için alışkanlık")
    button("WidgetSecond");assert_widget("WidgetSecond");assert_widget("0/4");assert_widget("TestHabit");assert_widget("1/4")
    screenshot("05-two-widgets")
    print("PASS actual AppWidgetHost two independent widget selections",flush=True)
    # Tapping a widget opens the authoritative app, never marks a day itself.
    tap(assert_widget("WidgetSecond"));text("WidgetSecond");text("0/4",False)
    screenshot("06-widget-tap-app")
    print("PASS widget tap opens app without marking",flush=True)
    # Archive selected habit using real app; widget must not fall back silently.
    tap(find(lambda n:"WidgetSecond alışkanlığını düzenle" in label(n)))
    text("Alışkanlığı düzenle")
    # A focused edit field can open Android IME, hiding the bottom of
    # the scrollable dialog. Dismiss only actual IME, then locate visibly.
    if "mInputShown=true" in shell("dumpsys","input_method"):
        back()
        if not has("Alışkanlığı düzenle"):
            tap(find(lambda n:"WidgetSecond alışkanlığını düzenle" in label(n)))
    visible_button("Arşivle")
    tap(find(lambda n:label(n).strip().lower() in {"ok","tamam","confirm"}))
    host();assert_widget("Alışkanlık seç veya ekle");assert_widget("TestHabit");assert_widget("1/4")
    screenshot("07-archived-widget")
    print("PASS archived selection gracefully unavailable; other widget unchanged",flush=True)
    # Change the emulator timezone through the platform shell. A stale snapshot
    # must not present progress as current; no exact alarms or background writes.
    old=shell("getprop","persist.sys.timezone").strip()
    zone="Pacific/Kiritimati" if old!="Pacific/Kiritimati" else "Pacific/Honolulu"
    shell("cmd","alarm","set-timezone",zone)
    assert_widget("Güncel bilgi için aç")
    screenshot("08-stale-widget")
    print("PASS timezone change invalidates widget display",flush=True)
    app();text("TestHabit");host();assert_widget("TestHabit")
    # Current local week can differ after timezone change. The snapshot must be
    # recalculated by the app, rather than guessing target progress in the host.
    assert_widget("Son görünüm:")
    screenshot("09-refreshed-widget")
    if old:shell("cmd","alarm","set-timezone",old)
    print("PASS actual widget refresh after reopening authoritative app",flush=True)
finally:
    try:screenshot("widget-last")
    except Exception:pass
    Path("android/smoke-artifacts/widget-logcat.txt").write_text(adb("logcat","-d","-t","500"))
