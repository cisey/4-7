"""Actual legacy APK upgrade + new settings UI and AppWidgetHost palette regression."""
from pathlib import Path
import sys, json, time, re, shlex
from datetime import date,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smoke import adb,shell,button,find,label,tap,text,has,visible_button,visible_text,screenshot,dump,scroll_down
from compact_helpers import app,host,top,HOST

LEGACY,CANDIDATE=sys.argv[1:]
P=json.loads(Path('android/widget-palettes.json').read_text())
def confirm(name,checked=True):
    visible_text(name)
    el=find(lambda n:label(n)==name and n.attrib.get('checkable')=='true')
    assert el.attrib.get('checked')==str(checked).lower(),el.attrib
def configure(slot):
    button('Configure widget '+str(slot));text('Widget için alışkanlıklar')
def save(enabled=True):
    el=text('Seçimi kaydet');assert el.attrib.get('enabled')==str(enabled).lower(),el.attrib
    if enabled:tap(el)
def set_opacity(value):
    for _ in range(5):
        try:
            n=find(lambda n:n.attrib.get('class')=='android.widget.SeekBar' and n.attrib.get('enabled')=='true',timeout=3);break
        except AssertionError:scroll_down()
    else:raise AssertionError('Missing opacity slider')
    a,b,c,d=map(int,re.findall(r'\d+',n.attrib['bounds']))
    # Values at either end are defined by the actual control, not direct preference editing.
    shell('input','tap',str(a+2 if value==30 else c-2),str((b+d)//2))
    text('%'+str(value))
def set_theme(key):
    top();visible_button(P[key][0]);confirm(P[key][0])
def inspect(slot,key,opacity,goal=False):
    names=P[key];_,bg,fg,muted,accent,on,track,cell,hit,gt,goaltext=names
    bg='#%02X'%((255*opacity+50)//100)+bg[1:]
    shell('am','force-stop','dev.cisey.fourseven.widgettest');adb('logcat','-c')
    args=['am','start','-W','-n',HOST,'--ei','hostHeightDp','180','--ei','verifyPaletteSlot',str(slot-1),
          '--es','expectedBg',bg,'--es','expectedText',fg,'--es','expectedAccent',accent,
          '--es','expectedGoal',hit,'--es','expectedCell',cell,'--ez','expectGoal',str(goal).lower()]
    # adb shell re-parses its command; quote hex colors so # is not a comment.
    shell(shlex.join(args))
    for _ in range(15):
        log=adb('logcat','-d','-s','FourSevenPalette:I')
        if 'PASS actual palette' in log or 'FAIL actual palette' in log:break
        time.sleep(.5)
    assert 'PASS actual palette' in log and 'FAIL actual palette' not in log,log

try:
    # Disposable emulator only. The old and candidate APKs share one CI signing key.
    adb('install',LEGACY)
    today=date.fromisoformat(shell('date','+%F').strip());week=today-timedelta(days=today.weekday())
    fixture={'version':2,'weekStart':1,'habits':[
      {'id':'theme-goal','name':'TemaHedef','note':'','created':week.isoformat(),'archived':False,
       'targets':[{'from':week.isoformat(),'target':1}],'days':[today.isoformat()],'pauses':[]},
      {'id':'theme-other','name':'TemaDiger','note':'','created':week.isoformat(),'archived':False,
       'targets':[{'from':week.isoformat(),'target':4}],'days':[],'pauses':[]}
    ]}
    file=Path('android/build/widget-theme-fixture.json');file.write_text(json.dumps(fixture));adb('push',str(file),'/sdcard/Download/'+file.name)
    app();top()
    if not has('Yedekten yükle'):visible_button('Ayarlar ve yedek')
    visible_button('Yedekten yükle')
    # DocumentsUI may open Recent with no indexed files. Navigate to Downloads
    # if necessary, then select the exact synthetic fixture (not another file).
    try:selected=find(lambda n:n.attrib.get('text','')==file.name,timeout=8)
    except AssertionError:
        tap(find(lambda n:"Show roots" in label(n) or "Open navigation drawer" in label(n),timeout=8))
        button("Downloads");selected=find(lambda n:n.attrib.get('text','')==file.name)
    tap(selected)
    tap(find(lambda n:label(n).strip().lower() in {'ok','tamam','confirm'}));top();text('TemaHedef',False)
    if has('Açık temaya geç'):button('Açık temaya geç')
    host(180);text('TemaHedef');text('TemaDiger')
    configure(2);button('Mercan tema');confirm('Mercan tema')
    button('TemaHedef');confirm('TemaHedef');confirm('TemaDiger',False)
    button('Seçimi kaydet')
    # Prove legacy persisted state before APK migration, not just UI taps.
    configure(2);confirm('Mercan tema');confirm('TemaHedef');confirm('TemaDiger',False)
    screenshot('widget-legacy-selection-before-upgrade')
    shell('input','keyevent','4');text('Configure widget 2')
    print('PASS actual legacy explicit selection and coral persisted before install -r',flush=True)
    # Real install -r, maintaining actual Android widget IDs and old shared prefs.
    adb('install','-r',CANDIDATE);app();top();text('TemaHedef',False);host(180)
    configure(2);confirm('Seçtiklerim');confirm('TemaHedef');confirm('TemaDiger',False);confirm('Mercan');visible_text('%100');button('Vazgeç')
    configure(1);confirm('Tüm aktif');confirm('Uygulamaya göre');visible_text('%100');button('Vazgeç')
    inspect(2,'coral',100,True);inspect(1,'auto_light',100,True)
    print('PASS actual legacy signed APK upgrade: coral and explicit selection preserved, old default follows app, both opacity 100',flush=True)
    # A real host tap crosses the weekly goal in both directions. The palette
    # verifier inspects each inflated flame bitmap (empty/filled and accessible).
    inspect(1,'auto_light',100,True)
    def goal_tile(status):
        return find(lambda n:n.attrib.get('content-desc','').startswith('TemaHedef,') and ', bugün' in n.attrib.get('content-desc','') and n.attrib.get('content-desc','').endswith(status))
    tap(goal_tile('tamamlandı'));goal_tile('işaretlenmedi');text('0/1',False)
    screenshot('goal-flame-hollow')
    inspect(1,'auto_light',100,False)
    tap(goal_tile('işaretlenmedi'));goal_tile('tamamlandı');text('1/1',False)
    screenshot('goal-flame-filled')
    inspect(1,'auto_light',100,True)
    print('PASS actual widget weekly target flame changes hollow/filled on undo and mark; count retained',flush=True)
    # In automatic mode, save must be enabled even for theme-only changes.
    configure(1);confirm('Tüm aktif');top();screenshot('showcase-widget-config-top')
    set_theme('ocean');set_opacity(30);screenshot('showcase-widget-config-theme-opacity');save()
    inspect(1,'ocean',30,True);inspect(2,'coral',100,True)
    configure(1);confirm('Okyanus');visible_text('%30');set_theme('amber');set_opacity(100);button('Vazgeç')
    inspect(1,'ocean',30,True);inspect(2,'coral',100,True)
    print('PASS real theme-only save/cancel: auto selection, opacity and other widget unchanged',flush=True)
    # All themes and every opacity endpoint applied to the actual host.
    for key in ('light','dark','coral','ocean','lavender','amber','auto_light'):
        configure(1);set_theme(key);set_opacity(100);save();inspect(1,key,100,True)
        configure(1);set_opacity(30);save();inspect(1,key,30,True)
        print('PASS actual palette',key,'100/30; filled and open tiles opaque, text opaque, rounded background alpha only',flush=True)
    configure(1);button('Seçtiklerim');confirm('TemaHedef');confirm('TemaDiger')
    button('TemaHedef');button('TemaDiger');save(False)
    button('TemaHedef');save(True)
    inspect(1,'auto_light',30,True);inspect(2,'coral',100,True)
    configure(1);confirm('Seçtiklerim');confirm('TemaHedef');confirm('TemaDiger',False);button('Vazgeç')
    screenshot('widget-settings-migration')
    result=shell('am','instrument','-w','dev.cisey.fourseven.widgettest/.WidgetStoreRegression')
    assert 'PASS store stale guard' in result,result
    print('PASS store stale guard: bridge sync between draft read and save cannot replace configuration',flush=True)
    print('PASS actual explicit none disabled, one enables save, independent settings and selection',flush=True)
finally:
    try:screenshot('widget-settings-last')
    except Exception:pass
    # Reset only our disposable CI emulator so the established regression suite starts fresh.
    for package in ('dev.cisey.fourseven.pilot','dev.cisey.fourseven.widgettest'):
        try:adb('uninstall',package)
        except Exception:pass
