"""Generate compact Android XML rounded shapes and typed Java palette data.

Background opacity is baked into the *fill only*. RemoteViews can select these
resources on API 24+, with no view alpha, custom host class, or dependency.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent
PALETTES=json.loads((ROOT/'widget-palettes.json').read_text())
def shape(fill,stroke,radius):
    return ('<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n'
            f'    <solid android:color="{fill}"/><stroke android:width="1dp" android:color="{stroke}"/><corners android:radius="{radius}dp"/>\n'
            '</shape>\n')
def build(res,java):
    for key,p in PALETTES.items():
        assert len(p)==11 and all(re.fullmatch(r'#[A-Fa-f0-9]{6}',v) for v in p[1:])
        _,bg,fg,muted,accent,on,track,cell,goal,gt,goaltext=p
        for opacity in range(30,101,5):
            alpha=(255*opacity+50)//100
            (res/f'widget_palette_{key}_{opacity}.xml').write_text(shape(f'#{alpha:02X}{bg[1:]}',track,20))
        for state,fill,stroke in [('open',cell,track),('future',cell,track),('today',cell,accent),('done',accent,accent),('goal',goal,goal)]:
            (res/f'widget_palette_{key}_{state}.xml').write_text(shape(fill,stroke,9))
    entries=',\n'.join('        {'+', '.join(json.dumps(v,ensure_ascii=False) for v in [key]+p)+'}' for key,p in PALETTES.items())
    java.parent.mkdir(parents=True,exist_ok=True)
    java.write_text('package dev.cisey.fourseven.pilot;\nfinal class WidgetPaletteData {\n    static final String[][] VALUES={\n'+entries+'\n    };\n}\n',encoding='utf-8')
if __name__=='__main__':
    build(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))
