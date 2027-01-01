"""Generate the static synthetic legacy widget-picker drawable.
No runtime/user data; optional developer-only Pillow dependency. 
The matching scalable preview is res/layout/habit_widget_preview.xml.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse
p=argparse.ArgumentParser()
p.add_argument('--font',required=True,help='Local bold sans-serif font with Turkish glyphs')
p.add_argument('--output',default=str(Path(__file__).parent/'res/drawable-nodpi/widget_preview_image.png'))
a=p.parse_args()
rows=[('Kitap',4,4,{0,1,2,3}),('Arapça',2,4,{0,2}),('Yürüyüş',0,4,set())]
labels=['Pt','Sa','Ça','Pe','Cu','Ct','Pz']
S=2; W=360; H=156
im=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(im)
def font(n):return ImageFont.truetype(a.font,round(n*S))
def rect(box,r,fill,outline=None,w=1):
    d.rounded_rectangle(tuple(round(v*S) for v in box),radius=round(r*S),fill=fill,outline=outline,width=round(w*S))
def txt(x,y,s,n,color,anchor='mm'):d.text((round(x*S),round(y*S)),s,font=font(n),fill=color,anchor=anchor)
rect((0.5,0.5,W-0.5,H-0.5),20,'#242321','#4B4945')
txt(9,22,'4/7',13,'#F7F4EF','lm');txt(W-9,22,'Örnek',10,'#B9B8B3','rm')
segments=[((18,4),(20,11),(10,15),(14,21)),((14,21),(16,23),(20,19),(21,16)),((21,16),(24,12),(23,10),(24,12)),((24,12),(28,16),(30,22),(29,28)),((29,28),(28,34),(23,37),(16,37)),((16,37),(8,37),(3,32),(3,26)),((3,26),(3,21),(7,17),(10,14)),((10,14),(8,20),(12,24),(14,19)),((14,19),(17,13),(19,8),(18,4))]
def flame(x,y,hit):
    pts=[]
    for first,b,c,e in segments:
        for k in range(13):
            t=k/12;u=1-t
            X=u**3*first[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t**3*e[0]
            Y=u**3*first[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t**3*e[1]
            pts.append((round((x+X*12/32)*S),round((y+Y*15/40)*S)))
    color='#F28C6C' if hit else '#F7F4EF'
    d.line(pts+[pts[0]],fill='#171B19',width=round(5*12/32*S),joint='curve')
    if hit:d.polygon(pts,fill=color)
    d.line(pts+[pts[0]],fill=color,width=max(1,round(2.8*12/32*S)),joint='curve')
def check(cx,cy):
    # Vector checkmark, independent of font glyph coverage.
    pts=[(round((cx-4)*S),round(cy*S)),(round((cx-1)*S),round((cy+3)*S)),(round((cx+4)*S),round((cy-4)*S))]
    d.line(pts,fill='#242321',width=round(2*S),joint='curve')
width=(W-16-28)/11.5
for i,(name,count,target,marks) in enumerate(rows):
    y=43+i*30;hit=count>=target;textcolor='#F7F4EF' if hit else '#E38568'
    nameWidth=2.4*width;txt(9,y+6,name,11,'#F7F4EF','lm');rect((9,y+16,8+nameWidth-4,y+19),1.5,'#4B4945')
    if count:rect((9,y+16,9+(nameWidth-5)*count/target,y+19),1.5,textcolor)
    x=8+nameWidth
    for j,day in enumerate(labels):
        left=x+2;right=left+width;marked=j in marks
        color='#F7F4EF' if marked and hit else '#E38568' if marked else '#33312E'
        outline='#E38568' if j==4 and not marked else '#4B4945' if not marked else None
        rect((left,y,right,y+24),8,color,outline)
        if marked:check((left+right)/2,y+12)
        else:txt((left+right)/2,y+12,day,10,'#E38568' if j==4 else '#B9B8B3')
        x+=width+4
    txt(x+14,y+12,f'{count}/{target}',11,textcolor);flame(x+25,y+4.5,hit)
im.save(a.output,optimize=True)
print(im.size,Path(a.output).stat().st_size)

