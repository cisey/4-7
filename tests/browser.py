"""Synthetic browser acceptance, no external services and no real user data."""
from datetime import datetime, timezone
from functools import partial
import http.server
import json
from pathlib import Path
import threading
import tempfile
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
KEY = "cisey.4-7.state.v1"
SCREENSHOTS = ROOT / "test-artifacts"
SCREENSHOTS.mkdir(exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

def contrast(fg,bg):
    def lum(rgb):
        if len(rgb)==4: rgb='#'+''.join(x*2 for x in rgb[1:])
        parts=[int(rgb[i:i+2],16)/255 for i in (1,3,5)]
        parts=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in parts]
        return sum(x*w for x,w in zip(parts,(.2126,.7152,.0722)))
    a,b=sorted((lum(fg),lum(bg)));return (b+.05)/(a+.05)

def add(page, name, note="",target="4"):
    page.locator("#add").click()
    page.locator("#habit-name").fill(name)
    page.locator("#habit-note").fill(note)
    page.locator("#habit-target").select_option(target)
    page.get_by_role("button",name="Kaydet",exact=True).click()
    expect(page.locator("#editor")).not_to_be_visible()

def model(page):
    return page.evaluate("(key)=>JSON.parse(localStorage.getItem(key))",KEY)

def layout(page,width,theme):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,theme)
    buttons=page.locator('button:visible,select:visible,input:not([type=file]):visible,summary:visible').all()
    for btn in buttons:
        rect=btn.bounding_box()
        assert rect["width"]>=43.9 and rect["height"]>=43.9,(width,theme,btn.inner_text(),rect)
    roles=page.evaluate("""()=>{const c=getComputedStyle(document.documentElement);return Object.fromEntries(['bg','surface','text','muted','control','accent','selected','good','on-accent','bad','warn','focus'].map(x=>[x,c.getPropertyValue('--'+x).trim()]))}""")
    for fg,bg in [('text','bg'),('text','surface'),('muted','bg'),('muted','surface'),('accent','bg'),('accent','surface'),('on-accent','accent'),('good','selected'),('bad','surface'),('warn','surface')]:
        assert contrast(roles[fg],roles[bg])>=4.5,(width,theme,fg,bg,contrast(roles[fg],roles[bg]))
    for fg,bg in [('control','surface'),('good','selected'),('focus','surface')]:
        assert contrast(roles[fg],roles[bg])>=3,(width,theme,fg,bg)
    print(f"PASS layout {width}px {theme}: no overflow, 44px controls, contrast")

def revise(page, target=None, note=None):
    page.locator(".habit-edit").first.click()
    page.locator("#target-scope").select_option("next")
    displayed=page.locator("#habit-target").input_value()
    if target is not None: page.locator("#habit-target").select_option(str(target))
    if note is not None: page.locator("#habit-note").fill(note)
    page.get_by_role("button",name="Kaydet",exact=True).click()
    expect(page.locator("#editor")).not_to_be_visible()
    return displayed

def week_start(page, start):
    if not page.locator("#week-start").is_visible():page.locator("#settings summary").click()
    state=model(page)
    if state and any(h["days"] or len(h["targets"])>1 for h in state["habits"]):
        page.once("dialog",lambda d:d.accept())
    page.locator("#week-start").select_option(str(start))
    expect(page.locator("#week-start")).to_have_value(str(start))
    page.wait_for_function("(v)=>JSON.parse(localStorage.getItem('cisey.4-7.state.v1'))?.weekStart===v",arg=start)

def restore(page, data):
    page.once("dialog",lambda d:d.accept())
    page.locator("#backup-file").set_input_files({"name":"synthetic.json","mimeType":"application/json","buffer":json.dumps(data).encode()})
    expect(page.locator("#notice")).to_have_text("Yedek doğrulandı ve yüklendi.")

def regression(browser,base):
    def fresh_page(day=23):
        ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
        page=ctx.new_page();page.clock.install(time=datetime(2026,12,day,10,tzinfo=timezone.utc));page.goto(base)
        return ctx,page
    ctx,a=fresh_page();add(a,"Synthetic");revise(a,6)
    original=model(a)["habits"][0]["targets"];week_start(a,0)
    expect(a.locator(".habit-footer")).to_contain_text("3 Oca")
    assert revise(a,note="note only")=="4"
    assert model(a)["habits"][0]["targets"]==original
    a.clock.fast_forward(4*86400000);a.evaluate("window.dispatchEvent(new Event('focus'))")
    assert revise(a,note="Sunday note")=="6"
    assert model(a)["habits"][0]["targets"]==original;ctx.close()
    ctx,a=fresh_page();week_start(a,0);add(a,"Synthetic");revise(a,6);week_start(a,1)
    revise(a,4);assert model(a)["habits"][0]["targets"]==[{"from":"2026-12-20","target":4},{"from":"2026-12-27","target":6},{"from":"2026-12-28","target":4}]
    expect(a.locator(".habit-footer")).to_contain_text("Gelecek hafta: 4/7");ctx.close()
    ctx,a=fresh_page(27)
    targets=[{"from":"2026-11-30","target":4},{"from":"2026-12-28","target":5},{"from":"2027-01-04","target":6}]
    data={"version":1,"weekStart":1,"habits":[{"id":"synthetic","name":"Synthetic","note":"","created":"2026-11-30","archived":False,"targets":targets,"days":[]}]}
    restore(a,data);assert revise(a,note="note only")=="5"
    assert model(a)["habits"][0]["targets"]==targets
    revise(a,7);assert model(a)["habits"][0]["targets"]==[targets[0],{"from":"2026-12-28","target":7},targets[2]]
    revise(a,4);assert model(a)["habits"][0]["targets"]==[targets[0],targets[2]];ctx.close()
    # Actual two-tab storage events and native picker. A synthetic delayed File.text
    # guarantees the other tab's write occurs while the app awaits the read.
    for picker in (False,True):
        ctx,a=fresh_page();add(a,"Baseline");old=model(a);b=ctx.new_page();b.clock.install(time=datetime(2026,12,23,10,tzinfo=timezone.utc));b.goto(base)
        expect(b.locator(".habit")).to_have_count(1)
        a.once("dialog",lambda d:d.accept())
        file={"name":"old.json","mimeType":"application/json","buffer":json.dumps(old).encode()}
        a.locator("#settings summary").click()
        if picker:
            with a.expect_file_chooser() as chooser:a.locator("#import").click()
            add(b,"Other tab new habit");expect(a.locator(".habit")).to_have_count(2)
            chooser.value.set_files(file)
        else:
            a.evaluate("""()=>{const original=File.prototype.text;File.prototype.text=async function(){const s=await original.call(this);await new Promise(r=>window.releaseRead=r);return s}}""")
            a.locator("#backup-file").set_input_files(file);a.wait_for_function('()=>typeof window.releaseRead==="function"')
            add(b,"Other tab new habit");expect(a.locator(".habit")).to_have_count(2)
            a.evaluate("window.releaseRead()")
        expect(a.locator("#error")).to_contain_text("Başka bir sekmede kayıt değişti")
        assert len(model(a)["habits"])==2 and model(a)==model(b)
        # A new deliberate retry can replace the state, so conflict is not permanent.
        if not picker:a.reload()
        restore(a,old);assert model(a)==old;ctx.close()
    # An already reached goal date must survive changing week boundaries.
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    a=ctx.new_page();a.clock.install(time=datetime(2026,1,5,10,tzinfo=timezone.utc));a.goto(base)
    add(a,"Synthetic",target="2");revise(a,4)
    original=model(a)["habits"][0]["targets"]
    a.clock.fast_forward(7*86400000);a.evaluate("window.dispatchEvent(new Event('focus'))")
    expect(a.locator(".count")).to_have_text("0/4")
    week_start(a,0)
    expect(a.locator(".count")).to_have_text("0/2")
    expect(a.locator(".habit-footer")).to_contain_text("Gelecek hafta: 4/7")
    assert revise(a,2)=="4"
    assert model(a)["habits"][0]["targets"]==original+[{"from":"2026-01-18","target":2}]
    week_start(a,1);expect(a.locator(".count")).to_have_text("0/4");ctx.close()
    # Rollback during an open editor must not overwrite the initial target.
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    a=ctx.new_page();a.clock.install(time=datetime(2026,1,5,10,tzinfo=timezone.utc));a.goto(base)
    add(a,"Synthetic",target="2");original=model(a)
    a.locator(".habit-edit").click()
    a.clock.set_system_time(datetime(2026,1,4,10,tzinfo=timezone.utc))
    a.locator("#habit-target").select_option("5")
    a.get_by_role("button",name="Kaydet",exact=True).click()
    expect(a.locator("#editor-error")).to_contain_text("tarihi")
    assert model(a)==original
    a.locator("#habit-target").select_option("2");a.locator("#habit-note").fill("not only")
    a.get_by_role("button",name="Kaydet",exact=True).click()
    expect(a.locator("#editor")).not_to_be_visible()
    assert model(a)["habits"][0]["targets"]==original["habits"][0]["targets"]
    assert model(a)["habits"][0]["note"]=="not only";ctx.close()
    # Multiple dated records regrouped into one week retain earlier dates;
    # the next-week boundary override must be the actual winning target.
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    a=ctx.new_page();a.clock.install(time=datetime(2026,1,11,10,tzinfo=timezone.utc));a.goto(base)
    targets=[{"from":"2026-01-05","target":2},{"from":"2026-01-12","target":4},{"from":"2026-01-13","target":6}]
    data={"version":1,"weekStart":0,"habits":[{"id":"synthetic","name":"Synthetic","note":"","created":"2026-01-05","archived":False,"targets":targets,"days":[]}]}
    restore(a,data);expect(a.locator(".habit-footer")).to_contain_text("Gelecek hafta: 6/7")
    a.locator(".habit-edit").click()
    a.locator("#target-scope").select_option("next")
    expect(a.locator("#habit-target")).to_have_value("6")
    expect(a.locator("#target-info")).to_contain_text("18 Ocak 2026")
    a.locator("#habit-target").select_option("5");a.get_by_role("button",name="Kaydet",exact=True).click()
    expect(a.locator("#editor")).not_to_be_visible()
    assert model(a)["habits"][0]["targets"]==targets+[{"from":"2026-01-18","target":5}]
    expect(a.locator(".habit-footer")).to_contain_text("Gelecek hafta: 5/7")
    # A future completion imported from another timezone is evidence that
    # the date has already been used. Target changes wait for clock recovery.
    data["weekStart"]=1;data["habits"][0]["days"]=["2026-01-12"]
    restore(a,data);a.locator(".habit-edit").click()
    a.locator("#habit-target").select_option("7");a.get_by_role("button",name="Kaydet",exact=True).click()
    expect(a.locator("#editor-error")).to_contain_text("Cihaz tarihi")
    assert model(a)==dict(data,version=2,habits=[dict(h,pauses=[]) for h in data["habits"]])
    ctx.close()
    print("PASS regressions: elapsed target regroup, rollback, grouped imported targets, prior backup and two-tab import scenarios")

def native_contract(browser,base):
    # A mocked native interface exercises the exact shared JS entry points and
    # native-only layout. Real Android picker/persistence are separately tested.
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    p=ctx.new_page();p.add_init_script("""window.FourSevenNative={
      themeChanged(v){window.nativeDark=v},openBackup(){window.opened=true},appVersion(){return "0.6.0-pilot"},
      publishWidgetSnapshot(s){window.widgetProjection=JSON.parse(s);return true},
      invalidateWidgetSnapshot(){window.widgetProjection=null;window.widgetInvalidations=(window.widgetInvalidations||0)+1},
      takeFocusHabit(){const id=window.widgetFocus||"";window.widgetFocus="";return id},
      beginExport(n){window.exportName=n;window.exportChunks=[];return true},
      exportChunk(s){window.exportChunks.push(s);return true},finishExport(){return true}
    }""")
    p.goto(base);expect(p.locator("html")).to_have_attribute("data-platform","android")
    expect(p.locator("footer")).not_to_be_visible()
    expect(p.locator(".identity p")).not_to_be_visible()
    layout(p,390,"light")
    add(p,"Native example")
    assert_progress(p.locator(".habit").first,0,4,3)
    projection=p.evaluate("()=>window.widgetProjection")
    assert len(projection["habits"])==1 and projection["habits"][0]["name"]=="Native example"
    assert "note" not in projection["habits"][0] and "days" not in projection["habits"][0]
    assert p.evaluate("()=>window.widgetInvalidations")>=1
    p.bring_to_front();expect(p.locator("#add")).to_be_focused()
    p.evaluate("(id)=>{window.widgetFocus=id;window.fourSevenFocusFromWidget()}",projection["habits"][0]["id"])
    expect(p.locator(".day[aria-current=date]")).to_be_focused()
    p.locator(".habit-edit").click()
    p.once("dialog",lambda d:d.accept())
    p.locator("#pause-button").click()
    expect(p.locator("#pause-button")).to_have_text("Bu haftayı sürdür")
    assert p.evaluate("()=>window.widgetProjection.habits[0].paused")
    p.locator("#cancel").click();expect(p.locator(".status")).to_contain_text("Duraklatıldı")
    expect(p.locator(".habit-progress")).not_to_be_visible()
    p.locator(".habit-edit").click();p.once("dialog",lambda d:d.accept());p.locator("#pause-button").click()
    expect(p.locator("#matrix-detail")).to_contain_text("gün kaldı")
    p.locator("#cancel").click();expect(p.locator(".status")).not_to_be_visible()
    assert_progress(p.locator(".habit").first,0,4,3)
    p.locator("#settings summary").click();expect(p.get_by_text("0.6.0-pilot",exact=False)).to_be_visible();p.locator("#export").click()
    expect(p.locator("#last-backup")).to_have_text("Son yedek: Henüz alınmadı")
    p.evaluate("()=>window.fourSevenExportSaved()")
    stamp=p.locator("#last-backup").inner_text();assert stamp!="Son yedek: Henüz alınmadı"
    original=model(p)
    assert p.evaluate("()=>JSON.parse(window.exportChunks.join(''))")==original
    p.locator("#import").click()
    expect(p.locator("#import")).to_be_disabled()
    p.evaluate("()=>window.fourSevenImportCancelled('')")
    expect(p.locator("#import")).to_be_enabled()
    add(p,"Second")
    p.locator("#import").click()
    p.evaluate("(text)=>window.fourSevenImportChunk(text)",json.dumps(original))
    p.once("dialog",lambda d:d.accept())
    p.evaluate("()=>window.fourSevenImportFinished()")
    expect(p.locator("#notice")).to_have_text("Yedek doğrulandı ve yüklendi.")
    assert model(p)==original
    assert len(p.evaluate("()=>window.widgetProjection.habits"))==1
    p.locator("#import").click()
    p.evaluate("()=>window.fourSevenImportChunk('invalid')")
    p.evaluate("()=>window.fourSevenImportFinished()")
    expect(p.locator("#error")).to_be_visible()
    assert model(p)==original
    p.locator("#add").click();assert p.evaluate("()=>window.fourSevenBack()") is True
    expect(p.locator("#editor")).not_to_be_visible()
    p.locator("#import").click()
    add(p,"Other update")
    updated=model(p)
    p.evaluate("(text)=>window.fourSevenImportChunk(text)",json.dumps(original))
    p.once("dialog",lambda d:d.accept())
    p.evaluate("()=>window.fourSevenImportFinished()")
    expect(p.locator("#error")).to_contain_text("Başka bir sekmede kayıt değişti")
    assert model(p)==updated
    expect(p.locator("#last-backup")).to_have_text(stamp)
    ctx.close()
    print("PASS shared Android bridge contract: compact layout, export, cancel, import, invalid backup, back and stale-state protection")

def native_history(browser,base):
    for width in (320,390):
        for theme in ("light","dark"):
            ctx=browser.new_context(viewport={"width":width,"height":844},color_scheme=theme,timezone_id="Europe/Istanbul")
            p=ctx.new_page();p.add_init_script("""window.FourSevenNative={themeChanged(){},openBackup(){},beginExport(){return true},exportChunk(){return true},finishExport(){return true}}""")
            p.clock.install(time=datetime(2026,12,30,12,tzinfo=timezone.utc));p.goto(base)
            add(p,"Initial")
            expect(p.locator("#previous")).to_be_enabled();expect(p.locator("#next")).to_be_enabled()
            expect(p.locator("#week-title")).to_have_text("Bu hafta")
            initial=model(p)
            assert p.locator(".day:disabled").count()==4
            for mode,previous,next_label in [("Haftalık","Önceki hafta","Sonraki hafta"),("Aylık","Önceki ay","Sonraki ay"),("Yıllık","Önceki yıl","Sonraki yıl")]:
                p.get_by_role("button",name=mode,exact=True).click()
                p.get_by_role("button",name=previous,exact=True).click()
                expect(p.locator("#summary")).to_have_text("Bu dönemde kayıt yok")
                expect(p.locator(".habit")).to_have_count(0)
                expect(p.locator("#add")).not_to_be_visible()
                p.get_by_role("button",name="Bugün",exact=True).click()
                p.get_by_role("button",name=next_label,exact=True).click()
                expect(p.locator("#summary")).to_have_text("Bu dönemde kayıt yok")
                expect(p.locator(".habit")).to_have_count(0)
                p.get_by_role("button",name=previous,exact=True).click()
                expect(p.locator(".habit")).to_have_count(1)
                assert model(p)==initial
            p.get_by_role("button",name="Aylık",exact=True).click()
            p.clock.set_system_time(datetime(2027,1,4,12,tzinfo=timezone.utc))
            p.evaluate("window.dispatchEvent(new Event('focus'))")
            expect(p.locator("#week-title")).to_contain_text("Ocak 2027")
            p.clock.set_system_time(datetime(2026,12,30,12,tzinfo=timezone.utc))
            p.evaluate("window.dispatchEvent(new Event('focus'))")
            expect(p.locator("#week-title")).to_contain_text("Aralık 2026")
            p.get_by_role("button",name="Haftalık",exact=True).click()
            data={"version":1,"weekStart":1,"habits":[
                {"id":"history","name":"Read","note":"","created":"2025-12-29","archived":False,
                 "targets":[{"from":"2025-12-29","target":2},{"from":"2026-12-28","target":4}],
                 "days":["2025-12-29","2025-12-30","2026-11-16","2026-11-17","2026-12-28","2026-12-29","2026-12-30"]},
                {"id":"archive","name":"Old","note":"","created":"2026-12-01","archived":True,
                 "targets":[{"from":"2026-11-30","target":1}],"days":["2026-12-02"]}]}
            p.locator("#settings summary").click();p.locator("#import").click()
            p.evaluate("(text)=>window.fourSevenImportChunk(text)",json.dumps(data))
            dialogs=[]
            def check_comparison(d):
                dialogs.append(d.message);d.accept()
            p.once("dialog",check_comparison);p.evaluate("()=>window.fourSevenImportFinished()")
            expect(p.locator("#notice")).to_have_text("Yedek doğrulandı ve yüklendi.")
            assert len(dialogs)==1 and "Mevcut: 1 alışkanlık" in dialogs[0] and "Yedek: 2 alışkanlık" in dialogs[0] and "son işaret 30 Ara 2026" in dialogs[0],dialogs
            p.locator("#settings summary").click()
            p.get_by_role("button",name="Aylık",exact=True).click()
            expect(p.locator("#week-title")).to_contain_text("Aralık 2026")
            first=p.locator(".history-card").first
            expect(first.locator(".history-stat")).to_have_text("3 gün")
            expect(first.locator(".month-week-score").last).to_have_text("3/4")
            assert first.locator(".history-day.done").count()==3
            assert first.locator("button").count()==0
            expect(p.locator(".history-card").nth(1).locator("h3")).to_contain_text("Arşivde")
            layout(p,width,theme)
            p.get_by_role("button",name="Önceki ay",exact=True).click();expect(p.locator("#week-title")).to_contain_text("Kasım 2026")
            expect(p.locator(".history-card").first.locator(".history-stat")).to_have_text("2 gün")
            p.get_by_role("button",name="Bugün",exact=True).click();expect(p.locator("#week-title")).to_contain_text("Aralık 2026")
            if width==320:p.screenshot(path=str(SCREENSHOTS/f"history-month-{theme}.png"),full_page=True)
            p.get_by_role("button",name="Yıllık",exact=True).click()
            expect(p.locator("#week-title")).to_have_text("2026")
            expect(p.locator(".history-card").first.locator(".history-current")).to_have_text("Bu hafta: 3/4")
            expect(p.locator(".history-card").first.locator(".history-stat")).to_contain_text("tamamlanan hafta")
            detail=p.locator(".history-card").first.locator(".annual-details")
            expect(detail.locator(".annual-detail-list")).not_to_be_visible()
            detail.locator("summary").click();expect(detail.locator("li").last).to_contain_text("3/4")
            assert model(p)==dict(data,version=2,habits=[dict(h,pauses=[]) for h in data["habits"]])
            layout(p,width,theme)
            detail.locator("summary").click();expect(detail.locator(".annual-detail-list")).not_to_be_visible()
            p.get_by_role("button",name="Önceki yıl",exact=True).click();expect(p.locator("#week-title")).to_have_text("2025")
            expect(p.locator(".history-card").first.locator(".history-stat")).to_have_text("1/1 tamamlanan hafta · 2 gün")
            p.get_by_role("button",name="Bugün",exact=True).click();expect(p.locator("#week-title")).to_have_text("2026")
            if width==320:p.screenshot(path=str(SCREENSHOTS/f"history-year-{theme}.png"),full_page=True)
            p.get_by_role("button",name="Haftalık",exact=True).click()
            expect(p.locator(".habit").first.locator(".count")).to_have_text("3/4")
            assert model(p)==dict(data,version=2,habits=[dict(h,pauses=[]) for h in data["habits"]])
            ctx.close()
    print("PASS Android history UI 320/390 both themes, free first-week/current/future navigation, rollover, month/year navigation, archived history and no data mutation")

def native_matrix(browser,base):
    for width in (320,390):
        for theme in ("light","dark"):
            ctx=browser.new_context(viewport={"width":width,"height":640},color_scheme=theme,timezone_id="Europe/Istanbul")
            p=ctx.new_page();p.add_init_script("""window.FourSevenNative={themeChanged(){},openBackup(){},beginExport(){return true},exportChunk(){return true},finishExport(){return true}}""")
            p.clock.install(time=datetime(2026,12,30,12,tzinfo=timezone.utc));p.goto(base)
            names=["Kitap okuma alışkanlığı","Her gün Arapça kelime çalış","Akşam yürüyüşü ve esneme"]
            for name in names:add(p,name,"15 dakika")
            expect(p.locator(".matrix-dates .matrix-date")).to_have_count(7)
            expect(p.locator(".matrix-card")).to_have_count(3)
            assert p.locator(".matrix-card .weekday").count()==0
            for name in names:expect(p.get_by_role("button",name=name+" alışkanlığını düzenle",exact=True)).to_be_visible()
            for day in p.locator(".matrix-card .day").all():
                bounds=day.bounding_box();assert bounds["width"]>=44 and bounds["height"]>=48,(width,bounds)
                visual=day.locator(".symbol").bounding_box();assert visual["width"]>=35 and visual["height"]>=40,(width,visual)
            last=p.locator(".matrix-card").last.bounding_box()
            assert last["y"]+last["height"]<=610,(width,last)
            assert all(x.bounding_box()["height"]<=100 for x in p.locator(".matrix-card").all())
            row=p.locator(".matrix-card").first
            assert row.locator(".day:disabled").count()==4
            # Habit created today: yesterday was inside its first target week.
            yesterday=row.locator('.day[data-day="2026-12-29"]')
            expect(yesterday).to_be_enabled();yesterday.click();expect(row.locator(".count")).to_have_text("1/4")
            yesterday.click();expect(row.locator(".count")).to_have_text("0/4")
            row.locator(".day[aria-current=date]").click();expect(row.locator(".count")).to_have_text("1/4")
            original=model(p);assert len(original["habits"][0]["days"])==1
            layout(p,width,theme)
            p.screenshot(path=str(SCREENSHOTS/f"matrix-{width}-{theme}.png"),full_page=True)
            row.locator(".habit-edit").click()
            expect(p.locator("#habit-name")).to_have_value(names[0])
            expect(p.locator("#habit-note")).to_have_value("15 dakika")
            expect(p.locator("#matrix-detail")).to_contain_text("1/4")
            expect(p.locator("#matrix-detail")).to_contain_text("3 gün kaldı")
            expect(p.locator("#matrix-detail")).to_contain_text("başarılı hafta")
            expect(p.locator("#archive-button")).to_be_visible();expect(p.locator("#pause-button")).to_be_visible()
            p.locator("#cancel").click()
            p.get_by_role("button",name="Aylık",exact=True).click()
            expect(p.locator(".matrix-dates")).to_have_count(0)
            p.get_by_role("button",name="Haftalık",exact=True).click()
            assert model(p)==original
            ctx.close()
    print("PASS Android compact matrix 320/390 both themes, 3 long names in viewport, 44x48 targets, direct mark, details, no repeated dates or data loss")

def native_usage(browser,base):
    # Istanbul midnight: on the existing live screen, yesterday stays editable;
    # the new local date unlocks exactly one day and refreshes widget data.
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    p=ctx.new_page();p.add_init_script("""window.FourSevenNative={themeChanged(){},publishWidgetSnapshot(s){window.snapshot=JSON.parse(s);return true},invalidateWidgetSnapshot(){}}""")
    p.clock.install(time=datetime(2026,12,29,20,59,tzinfo=timezone.utc));p.goto(base)
    for name in ("Kitap","Arapca","Ingilizce","Egzersiz"):add(p,name)
    row=p.locator(".matrix-card").first
    expect(row.locator('.day[data-day="2026-12-28"]')).to_be_enabled()
    row.locator('.day[data-day="2026-12-28"]').click()
    expect(row.locator('.count')).to_have_text('1/4')
    expect(row.locator('.day[data-day="2026-12-30"]')).to_be_disabled()
    assert p.evaluate('window.snapshot.date')=='2026-12-29'
    assert len(p.evaluate('window.snapshot.habits'))==4
    p.clock.fast_forward(120000)
    expect(row.locator('.day[data-day="2026-12-30"]')).to_be_enabled()
    row.locator('.day[data-day="2026-12-29"]').click()
    expect(row.locator('.count')).to_have_text('2/4')
    assert p.evaluate('window.snapshot.date')=='2026-12-30'
    assert p.evaluate('window.snapshot.habits[0].marks')=='110----'
    expect(row.locator('.day[data-day="2026-12-31"]')).to_be_disabled()
    before=model(p);p.reload();assert model(p)==before
    p.locator('#previous').click();expect(p.locator('.matrix-card')).to_have_count(0)
    p.locator('#today').click();expect(row.locator('.count')).to_have_text('2/4')
    ctx.close();print('PASS Android native entry contract: four habits, forgotten first-week days, local midnight, future lock, reload and earlier empty week')

def native_target_scope(browser,base):
    ctx=browser.new_context(viewport={"width":390,"height":844},timezone_id="Europe/Istanbul")
    p=ctx.new_page();p.add_init_script("""window.FourSevenNative={themeChanged(){},openBackup(){},publishWidgetSnapshot(s){window.snapshot=JSON.parse(s);return true},invalidateWidgetSnapshot(){}}""")
    p.clock.install(time=datetime(2026,12,29,12,tzinfo=timezone.utc));p.goto(base)
    fixture={"version":2,"weekStart":1,"habits":[{"id":"target","name":"Arapça","note":"","created":"2026-12-21","archived":False,"targets":[{"from":"2026-12-21","target":4},{"from":"2027-01-04","target":6}],"days":["2026-12-21","2026-12-22","2026-12-28"],"pauses":[]}]}
    p.locator("#settings summary").click();p.locator("#import").click();p.evaluate("(text)=>window.fourSevenImportChunk(text)",json.dumps(fixture));p.once("dialog",lambda d:d.accept());p.evaluate("()=>window.fourSevenImportFinished()")
    expect(p.locator(".count")).to_have_text("1/4")
    p.locator(".habit-edit").click();expect(p.locator("#target-scope")).to_have_value("current");expect(p.locator("#habit-target")).to_have_value("4")
    expect(p.locator("#target-info")).to_contain_text("28 Aralık 2026")
    p.locator("#habit-target").select_option("6");p.get_by_role("button",name="Kaydet",exact=True).click()
    expect(p.locator(".count")).to_have_text("1/6");assert p.evaluate("window.snapshot.habits[0].target")==6
    assert model(p)["habits"][0]["days"]==fixture["habits"][0]["days"]
    assert model(p)["habits"][0]["targets"]==[{"from":"2026-12-21","target":4},{"from":"2026-12-28","target":6},{"from":"2027-01-04","target":6}]
    p.locator("#previous").click();expect(p.locator(".count")).to_have_text("2/4");p.locator("#today").click()
    p.locator(".habit-edit").click();p.locator("#habit-target").select_option("5");p.locator("#target-scope").select_option("next")
    expect(p.locator("#habit-target")).to_have_value("5");expect(p.locator("#target-info")).to_contain_text("4 Ocak 2027")
    p.get_by_role("button",name="Kaydet",exact=True).click();expect(p.locator("#editor")).not_to_be_visible()
    expect(p.locator(".count")).to_have_text("1/6")
    assert model(p)["habits"][0]["targets"][-1]=={"from":"2027-01-04","target":5}
    assert p.evaluate("window.snapshot.habits[0].target")==6
    p.clock.fast_forward(7*86400000);p.evaluate("window.dispatchEvent(new Event('focus'))")
    expect(p.locator(".count")).to_have_text("0/5");assert p.evaluate("window.snapshot.habits[0].target")==5
    p.locator("#previous").click();expect(p.locator(".count")).to_have_text("1/6")
    ctx.close();print("PASS exact Android entry target scope: current 4→6, scheduled 5 next, older 2/4, marks and widget target preserved")

def assert_progress(card,count,target,height=4):
    track=card.locator(".habit-progress")
    assert track.count()==1
    expect(track).to_have_attribute("aria-hidden","true")
    assert track.is_visible()
    outer=track.bounding_box()
    assert outer["height"]==height
    ratio=track.locator(".habit-progress-fill").evaluate(
        "(el)=>el.getBoundingClientRect().width/el.parentElement.getBoundingClientRect().width")
    assert abs(ratio-min(1,count/target))<.01,(count,target,ratio)



def web_parity(browser,base):
    # Real PWA, not a mocked Android bridge; deterministic Turkish calendar.
    for width in (320,390,1366):
        for theme in ("light","dark"):
            ctx=browser.new_context(viewport={"width":width,"height":900},color_scheme=theme,timezone_id="Europe/Istanbul",accept_downloads=True)
            p=ctx.new_page();errs=[];p.on("pageerror",lambda err: errs.append(str(err)))
            p.clock.install(time=datetime(2026,12,30,12,tzinfo=timezone.utc));p.goto(base)
            expect(p.locator(".history-selector")).to_be_visible()
            expect(p.locator("#previous")).to_be_enabled();expect(p.locator("#next")).to_be_enabled()
            p.locator("#previous").click();expect(p.locator("#add")).not_to_be_visible()
            expect(p.locator("#summary")).to_have_text("Bu dönemde kayıt yok")
            p.get_by_role("button",name="Bugün",exact=True).click()
            add(p,"Örnek · Arapça")
            row=p.locator(".habit").first
            expect(row.locator('.day[data-day="2026-12-28"]')).to_be_enabled()
            row.locator('.day[data-day="2026-12-28"]').click()
            expect(row.locator(".count")).to_have_text("1/4")
            expect(row.locator('.day[data-day="2026-12-31"]')).to_be_disabled()
            original=model(p)
            row.locator(".habit-edit").click();expect(p.locator("#target-scope")).to_have_value("current")
            p.locator("#habit-target").select_option("6");p.get_by_role("button",name="Kaydet",exact=True).click()
            expect(row.locator(".count")).to_have_text("1/6");assert_progress(row,1,6)
            assert model(p)["habits"][0]["days"]==original["habits"][0]["days"]
            row.locator(".habit-edit").click();p.locator("#target-scope").select_option("next")
            expect(p.locator("#target-info")).to_contain_text("4 Ocak 2027")
            p.locator("#habit-target").select_option("5");p.get_by_role("button",name="Kaydet",exact=True).click()
            expect(p.locator("#editor")).not_to_be_visible()
            expect(row.locator(".count")).to_have_text("1/6")
            assert model(p)["habits"][0]["targets"][-1]=={"from":"2027-01-04","target":5}
            row.locator(".habit-edit").click();p.once("dialog",lambda d:d.accept());p.locator("#pause-button").click()
            expect(p.locator("#pause-button")).to_have_text("Bu haftayı sürdür")
            p.locator("#cancel").click();expect(row.locator(".habit-progress")).not_to_be_visible()
            expect(p.locator("#summary")).to_contain_text("duraklatıldı")
            row.locator(".habit-edit").click();p.once("dialog",lambda d:d.accept());p.locator("#pause-button").click()
            p.locator("#cancel").click();assert_progress(row,1,6)
            baseline=model(p)
            p.get_by_role("button",name="Aylık",exact=True).click()
            expect(p.locator("#week-title")).to_contain_text("Aralık 2026")
            expect(p.locator(".history-card .history-stat")).to_have_text("1 gün")
            expect(p.locator(".history-day.done")).to_have_count(1)
            expect(p.locator(".history-card .month-week-score").last).to_have_text("1/6")
            assert p.locator(".history-card button").count()==0
            layout(p,width,theme)
            if width==390:p.screenshot(path=str(SCREENSHOTS/f"web-month-{theme}.png"),full_page=True)
            p.get_by_role("button",name="Önceki ay",exact=True).click();expect(p.locator("#summary")).to_have_text("Bu dönemde kayıt yok")
            p.get_by_role("button",name="Bugün",exact=True).click()
            p.get_by_role("button",name="Yıllık",exact=True).click()
            expect(p.locator(".history-card .history-current")).to_have_text("Bu hafta: 1/6")
            detail=p.locator(".annual-details")
            detail.locator("summary").click();expect(detail.locator("li").last).to_contain_text("1/6")
            layout(p,width,theme)
            if width==390:p.screenshot(path=str(SCREENSHOTS/f"web-year-{theme}.png"),full_page=True)
            p.get_by_role("button",name="Haftalık",exact=True).click()
            assert model(p)==baseline
            # Backup download label reports request only; restore comparison names both states.
            p.locator("#settings summary").click()
            expect(p.locator("#last-backup")).to_have_text("Son yedek indirme isteği: Henüz istek yok")
            with p.expect_download() as d:p.locator("#export").click()
            saved=json.loads(Path(d.value.path()).read_text(encoding="utf-8"));assert saved==baseline
            expect(p.locator("#last-backup")).to_contain_text("Son yedek indirme isteği:")
            assert "Henüz istek yok" not in p.locator("#last-backup").inner_text()
            dialogs=[]
            def compare(d):
                dialogs.append(d.message);d.accept()
            p.once("dialog",compare);p.locator("#backup-file").set_input_files({"name":"web.json","mimeType":"application/json","buffer":json.dumps(saved).encode()})
            expect(p.locator("#notice")).to_have_text("Yedek doğrulandı ve yüklendi.")
            assert "Mevcut: 1 alışkanlık" in dialogs[0] and "Yedek: 1 alışkanlık" in dialogs[0] and "son işaret" in dialogs[0]
            assert model(p)==baseline
            p.reload();assert model(p)==baseline
            p.clock.fast_forward(7*86400000);p.evaluate("window.dispatchEvent(new Event('focus'))")
            expect(row.locator(".count")).to_have_text("0/5")
            p.locator("#previous").click();expect(row.locator(".count")).to_have_text("1/6")
            assert_progress(row,1,6)
            p.locator("#today").click()
            assert not errs,errs
            ctx.close()
    print("PASS real PWA parity: six responsive/theme cases, free history, backfill, target scopes, pause, annual details, backup request/confirmation, reload and next week")

def native_widget_journal(browser,base):
    ctx=browser.new_context(viewport={"width":390,"height":780})
    p=ctx.new_page();p.add_init_script("""window.journal=[];window.acks=0;window.failAck=false;
      window.FourSevenNative={themeChanged(){},publishWidgetSnapshot(s){return window.journal.length===0},
        invalidateWidgetSnapshot(){},beginWidgetSync(){return JSON.stringify({revision:'1',changes:window.journal})},
        acknowledgeWidgetMarks(){if(window.failAck)return false;window.acks++;window.journal=[];return true}};
    """)
    p.clock.install(time=datetime(2026,12,29,10,tzinfo=timezone.utc))
    p.goto(base);add(p,"Widget journal")
    ident=model(p)["habits"][0]["id"]
    change={"id":ident,"day":"2026-12-28","marked":True,"observed":"2026-12-29"}
    p.evaluate("(c)=>{window.journal=[c];window.failAck=true;window.fourSevenRefreshDate()}",change)
    assert model(p)["habits"][0]["days"]==["2026-12-28"] and p.evaluate("window.acks")==0
    p.evaluate("()=>{window.failAck=false;window.fourSevenRefreshDate()}")
    assert model(p)["habits"][0]["days"]==["2026-12-28"] and p.evaluate("window.acks")==1
    # Reload after the acknowledgment, then retry a failed authoritative write.
    p.reload();expect(p.locator(".habit").first.locator(".count")).to_have_text("1/4")
    p.evaluate("""([key,c])=>{window.journal=[{...c,marked:false}];
        const old=Storage.prototype.setItem;
        Storage.prototype.setItem=function(k,v){if(k===key)throw new Error('write denied');return old.call(this,k,v)};
        window.fourSevenRefreshDate()}""",[KEY,change])
    assert model(p)["habits"][0]["days"]==["2026-12-28"] and p.evaluate("window.journal.length")==1
    print("PASS widget absolute replay, acknowledgement failure/retry, restart and storage failure preservation")
    ctx.close()

def screenshot_gallery(browser,base):
    for width in (320,390,1366):
        ctx=browser.new_context(viewport={"width":width,"height":844})
        p=ctx.new_page();errors=[];requests=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        ctx.on("request",lambda r:requests.append(r.url))
        p.goto(base)
        expect(p.get_by_role("link",name="APK indir")).to_have_attribute("href","https://github.com/cisey/4-7/releases/latest")
        p.locator("#theme").click()
        theme=p.locator("html").get_attribute("data-theme")
        with ctx.expect_page() as opened:
            p.get_by_role("link",name="Ekran görüntüleri").click()
        g=opened.value;g.on("pageerror",lambda e:errors.append(str(e)));g.wait_for_load_state()
        expect(g.locator("h1")).to_have_text("Ekran görüntüleri")
        expect(g.locator("html")).to_have_attribute("data-theme",theme)
        assert g.locator("figure img").count()==8
        g.locator("figure img").evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
        g.wait_for_function("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0&&i.alt)")
        for shade in ("light","dark"):
            if g.locator("html").get_attribute("data-theme")!=shade:g.locator("#gallery-theme").click()
            layout(g,width,shade)
            expect(g.get_by_role("link",name="Alışkanlıklara dön",exact=False)).to_be_visible()
            g.screenshot(path=str(SCREENSHOTS/f"gallery-{width}-{shade}.png"),full_page=True)
        g.get_by_role("link",name="Alışkanlıklara dön",exact=False).click()
        expect(g.locator("#add")).to_be_visible()
        expect(g.locator("html")).to_have_attribute("data-theme","dark")
        assert not errors and all(u.startswith(base) for u in requests),(errors,requests)
        ctx.close()
    print("PASS screenshot gallery: eight images, web footer link, theme parity, 320/390/1366, accessibility, no external requests")

def run():
    # Serve the repo under a non-root path, as it will be on GitHub Pages.
    with http.server.ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT.parent))) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        base=f"http://127.0.0.1:{server.server_port}/{ROOT.name}/"
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            requests=[]
            for width in (320,390,1366):
                for theme in ("light","dark"):
                    ctx=browser.new_context(viewport={"width":width,"height":900},color_scheme=theme,timezone_id="Europe/Istanbul",accept_downloads=True)
                    page=ctx.new_page()
                    errs=[];page.on("pageerror",lambda err: errs.append(str(err)))
                    page.on("request",lambda req: requests.append(req.url))
                    page.clock.install(time=datetime(2026,12,30,12,tzinfo=timezone.utc))
                    page.goto(base)
                    expect(page.locator("html")).to_have_attribute("data-theme",theme)
                    expect(page.locator("#summary")).to_have_text("Henüz alışkanlık yok")
                    layout(page,width,theme)
                    links=page.locator("footer .footer-links a")
                    assert links.count()==5
                    expected=["https://cisey.github.io/","https://github.com/cisey/4-7/","https://github.com/cisey/4-7/releases/latest","screenshots.html","https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara"]
                    assert [a.get_attribute("href") for a in links.all()]==expected
                    for a in links.all():
                        box=a.bounding_box()
                        assert box["width"]>=43.9 and box["height"]>=43.9,(width,theme,box)
                        assert a.get_attribute("target")=="_blank"
                        assert "noopener" in a.get_attribute("rel")
                    # For the mock evidence screens only, labels explicitly say example.
                    add(page,"Örnek · Arapça","15 dakika")
                    add(page,"Örnek · Kitap okuma","20 dakika","3")
                    expect(page.locator(".habit")).to_have_count(2)
                    first=page.locator(".habit").first
                    assert first.locator(".day").count()==7
                    assert first.locator(".count").inner_text()=="0/4"
                    assert_progress(first,0,4)
                    for i in range(3):first.locator(".day").nth(i).click()
                    expect(first.locator(".count")).to_have_text("3/4")
                    assert_progress(first,3,4)
                    for i in range(3):page.locator(".habit").nth(1).locator(".day").nth(i).click()
                    expect(page.locator(".habit").nth(1).locator(".status")).to_have_text("✓ Hedef tamamlandı")
                    expect(page.locator("#summary")).to_have_text("1 / 2 hedef tamamlandı")
                    assert_progress(page.locator(".habit").nth(1),3,3)
                    layout(page,width,theme)
                    assert first.locator(".day").nth(3).is_disabled()
                    page.locator(".habit").first.locator(".day").nth(2).click()
                    expect(first.locator(".count")).to_have_text("2/4")
                    assert_progress(first,2,4)
                    page.locator(".habit").first.locator(".day").nth(2).focus()
                    page.keyboard.press("Space")
                    expect(first.locator(".count")).to_have_text("3/4")
                    assert_progress(first,3,4)
                    if (width,theme) in [(390,"light"),(390,"dark"),(1366,"light")]:
                        page.screenshot(path=str(SCREENSHOTS/f"{width}-{theme}.png"),full_page=True)
                    if width==390 and theme=="light":
                        # Actual controls, persistence, validation, next week goal, archive, backup, PWA.
                        page.locator(".habit").first.locator(".habit-edit").click()
                        page.locator("#habit-name").fill("Örnek · Dil çalışması")
                        page.locator("#target-scope").select_option("next")
                        page.locator("#habit-target").select_option("5")
                        page.get_by_role("button",name="Kaydet",exact=True).click()
                        expect(page.locator(".habit").first.locator(".count")).to_have_text("3/4")
                        expect(page.locator(".habit").first.locator(".habit-footer")).to_contain_text("Gelecek hafta: 5/7")
                        page.reload();expect(page.locator(".habit").first.locator("h3")).to_have_text("Örnek · Dil çalışması")
                        page.locator("#settings summary").click()
                        with page.expect_download() as dl:page.locator("#export").click()
                        data=json.loads(Path(dl.value.path()).read_text(encoding="utf-8"))
                        assert data==model(page) and len(data["habits"])==2
                        original=model(page)
                        page.locator("#backup-file").set_input_files({"name":"bad.json","mimeType":"application/json","buffer":b'{"version":99}'})
                        expect(page.locator("#error")).to_be_visible()
                        assert model(page)==original
                        page.once("dialog",lambda dialog:dialog.dismiss())
                        page.locator("#week-start").select_option("0")
                        assert model(page)["weekStart"]==1
                        page.once("dialog",lambda dialog:dialog.accept())
                        page.locator("#week-start").select_option("0")
                        expect(page.locator("#week-range")).to_contain_text("27 Ara")
                        assert model(page)["weekStart"]==0 and model(page)["habits"][0]["days"]==original["habits"][0]["days"]
                        page.locator(".habit").first.locator(".habit-edit").click()
                        page.once("dialog",lambda dialog:dialog.accept())
                        page.locator("#archive-button").click()
                        expect(page.locator(".habit")).to_have_count(1)
                        page.locator("#archive summary").click()
                        page.locator("#archived-habits").get_by_role("button",name="Geri al").click()
                        expect(page.locator(".habit")).to_have_count(2)
                        # Restore validated saved copy. Explicit action replaces, not implicit merge.
                        page.once("dialog",lambda dialog:dialog.accept())
                        page.locator("#backup-file").set_input_files({"name":"valid.json","mimeType":"application/json","buffer":json.dumps(original).encode()})
                        expect(page.locator("#notice")).to_have_text("Yedek doğrulandı ve yüklendi.")
                        assert model(page)==original
                        # Storage refusal must not show optimistic success.
                        page.evaluate("""(key)=>{const old=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===key)throw new Error('simulated storage failure');return old.call(this,k,v)}}""",KEY)
                        page.locator(".habit").first.locator(".day").nth(0).click()
                        expect(page.locator("#error")).to_contain_text("simulated storage failure")
                        assert model(page)==original
                        page.reload();expect(page.locator(".habit").first.locator(".count")).to_have_text("3/4")
                        page.wait_for_function("navigator.serviceWorker.controller!==null")
                        # Every installed resource is scoped and offline.
                        manifest=page.evaluate("()=>fetch('manifest.webmanifest').then(r=>r.json())")
                        assert manifest["scope"]=="./" and len(manifest["icons"])==3
                        for icon in manifest["icons"]:
                            assert page.request.get(base+icon["src"]).ok
                        ctx.set_offline(True);page.reload()
                        expect(page.locator(".habit").first.locator(".count")).to_have_text("3/4")
                        page.locator(".habit").first.locator(".day").nth(0).click()
                        expect(page.locator(".habit").first.locator(".count")).to_have_text("2/4")
                        # Missed weeks are not lost. New target applies next week.
                        page.clock.fast_forward(7*24*60*60*1000)
                        page.evaluate("window.dispatchEvent(new Event('focus'))")
                        expect(page.locator(".habit").first.locator(".count")).to_have_text("0/5")
                        page.locator("#previous").click()
                        expect(page.locator(".habit").first.locator(".count")).to_have_text("2/4")
                        ctx.set_offline(False);page.evaluate("(key)=>localStorage.setItem(key,'{broken')",KEY)
                        page.reload()
                        expect(page.locator("#error")).to_contain_text("Kayıtlar okunamadı")
                        expect(page.locator("#add")).to_be_disabled()
                        assert page.evaluate("(key)=>localStorage.getItem(key)",KEY)=="{broken"
                        print("PASS create, toggles, keyboard, edit, backup validation, confirmed week regroup, archive, restore, storage fault, offline/reload, week rollover, corrupt storage")
                    assert not errs,errs
                    ctx.close()
            assert all(url.startswith(base) for url in requests), [url for url in requests if not url.startswith(base)]
            regression(browser,base)
            native_contract(browser,base)
            native_history(browser,base)
            native_matrix(browser,base)
            native_usage(browser,base)
            native_target_scope(browser,base)
            native_widget_journal(browser,base)
            web_parity(browser,base)
            screenshot_gallery(browser,base)
            browser.close()
            print("PASS all browser targets; zero external application requests")
        server.shutdown()

if __name__=="__main__":run()
