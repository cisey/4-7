"""Actual API35 picker and fallback acceptance on disposable emulator only."""
from pathlib import Path
import sys,time,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,add,text,find,label,tap,screenshot,dump,scroll_down,OUT
from compact_helpers import app,HOST
APP='dev.cisey.fourseven.pilot'
HOST_PKG='dev.cisey.fourseven.widgettest'
assert shell('getprop','ro.kernel.qemu').strip()=='1' and 'emulator-' in adb('devices')
candidate=sys.argv[1]
class PreviewPrivacyError(RuntimeError):pass

def render(mode):
    shell('am','force-stop',HOST_PKG);adb('logcat','-c')
    shell('am','start','-W','-n',HOST,'--es','previewMode',mode)
    for _ in range(12):
        log=adb('logcat','-d','-s','FourSevenPickerTest:I')
        if 'PASS actual' in log or 'FAIL picker' in log:break
        time.sleep(.5)
    assert 'PASS actual' in log and 'FAIL picker' not in log,log
    print(log,flush=True);time.sleep(.3);screenshot('picker-preview-'+mode)
    if mode!='image':
        for value in ('Örnek','Kitap','Arapça','Yürüyüş','4/4','2/4','0/4'):text(value)
        assert not any('ZZZPrivateDemo' in label(n) for n in dump().iter('node'))
    return log

def launcher_picker():
    # Actual launcher menu is OEM/platform-specific. Report exact capture
    # or a skipped launcher path; verified host render above is mandatory.
    shell('input','keyevent','3');time.sleep(1)
    width,height=map(int,re.findall(r'(\d+)x(\d+)',shell('wm','size'))[-1])
    for y in (int(height*.43),int(height*.58),int(height*.30)):
        shell('input','swipe',str(width//2),str(y),str(width//2),str(y),'900')
        try:
            menu=find(lambda n:label(n).strip().lower()=='widgets',timeout=5);tap(menu);break
        except AssertionError:shell('input','keyevent','3');time.sleep(.4)
    else:raise AssertionError('Launcher Widgets menu not exposed')
    # The test emulator has English system UI. Match actual provider label
    # (not the CI-only host). Some launchers expose the app via search.
    for _ in range(6):
        try:entry=find(lambda n:label(n).strip()=='4/7',timeout=4);tap(entry);break
        except AssertionError:scroll_down()
    else:raise AssertionError('4/7 provider not exposed in launcher list')
    time.sleep(1.5);screenshot('picker-actual-launcher')
    nodes=[label(n) for n in dump().iter('node')]
    (OUT/'picker-launcher-text.txt').write_text('\n'.join(nodes),encoding='utf8')
    if any('ZZZPrivateDemo' in value for value in nodes):
        raise PreviewPrivacyError('Private synthetic sentinel leaked into launcher preview')
    if all(any(value in item for item in nodes) for value in ('Kitap','Arapça','Yürüyüş','4/4','2/4','0/4')):
        print('PASS actual launcher picker exposed synthetic preview text',flush=True)
    else:print('CAPTURE actual launcher picker screen; inspect image for demo contents',flush=True)

try:
    adb('install',candidate);adb('logcat','-c');app();text('Henüz alışkanlık yok')
    log=adb('logcat','-d','-s','FourSevenPreview:I')
    assert 'Synthetic picker preview published' in log or 'static fallback available' in log,log
    print(log,flush=True)
    add('ZZZPrivateDemo');text('ZZZPrivateDemo',False)
    render('layout');render('generated');render('image')
    try:launcher_picker()
    except PreviewPrivacyError:raise
    except Exception as exc:
        print('LAUNCHER PICKER CAPTURE unavailable:',exc,flush=True)
        screenshot('picker-launcher-unavailable')
    print('PASS real host preview/fallback with synthetic private-data sentinel absent',flush=True)
finally:
    # Never execute outside disposable emulator; leave old regression fixture clean.
    for pkg in (APP,HOST_PKG):
        try:adb('uninstall',pkg)
        except Exception:pass
