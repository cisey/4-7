"""Source-level checks of generated Android resources, independent of emulator."""
from pathlib import Path
import tempfile,xml.etree.ElementTree as ET
from generate_widget_palettes import PALETTES,build

def luminance(h):
    rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return sum(v*w for v,w in zip([v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb],(.2126,.7152,.0722)))
def contrast(a,b):
    low,high=sorted((luminance(a),luminance(b)));return (high+.05)/(low+.05)
N='{http://schemas.android.com/apk/res/android}'
assert set(PALETTES)=={'auto_light','auto_dark','light','dark','coral','ocean','lavender','amber'}
with tempfile.TemporaryDirectory() as tmp:
    res=Path(tmp);build(res,res/'WidgetPaletteData.java')
    assert len(list(res.glob('*.xml')))==8*(15+5)
    for name,p in PALETTES.items():
        _,bg,fg,muted,accent,on,track,cell,goal,gt,gtext=p
        coral='#B94A31' if name in ('auto_light','light') else '#F28C6C'
        assert contrast(coral,bg)>=4.5,(name,'goal flame',contrast(coral,bg))
        for a,b in ((fg,bg),(muted,bg),(accent,bg),(muted,cell),(on,accent),(gt,goal),(gtext,bg),(accent,cell)):
            assert contrast(a,b)>=4.5,(name,a,b,contrast(a,b))
        for opacity in range(30,101,5):
            root=ET.parse(res/f'widget_palette_{name}_{opacity}.xml').getroot()
            assert root.find('solid').get(N+'color')==f'#{(255*opacity+50)//100:02X}{bg[1:]}'
            assert root.find('corners').get(N+'radius')=='20dp'
        for state,expected in [('open',cell),('future',cell),('today',cell),('done',accent),('goal',goal)]:
            root=ET.parse(res/f'widget_palette_{name}_{state}.xml').getroot()
            assert root.find('solid').get(N+'color')==expected and len(expected)==7
            assert root.find('corners').get(N+'radius')=='9dp'
print('PASS 8 effective palettes, 64 default contrast checks >=4.5, 8 goal-flame contrast checks, 120 rounded background alpha levels and 40 opaque tile resources')
