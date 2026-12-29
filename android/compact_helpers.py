"""Shared ADB helpers for actual compact and resize scenarios."""
import re
from smoke import shell
APP="dev.cisey.fourseven.pilot/.MainActivity"
HOST="dev.cisey.fourseven.widgettest/.WidgetHostActivity"
def app():shell("am","start","-W","-n",APP)
def host(height=None,verify_tiles=False):
    shell("am","force-stop","dev.cisey.fourseven.widgettest")
    args=["am","start","-W","-n",HOST]
    if height:args+=["--ei","hostHeightDp",str(height)]
    if verify_tiles:args+=["--ez","verifyTiles","true"]
    shell(*args)
def top():
    width,height=map(int,re.findall(r"(\d+)x(\d+)",shell("wm","size"))[-1])
    for _ in range(2):shell("input","swipe",str(width//2),str(int(height*.25)),str(width//2),str(int(height*.85)),"400")
