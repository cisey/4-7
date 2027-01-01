"""Static provider metadata and privacy regression for the synthetic picker."""
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
root=Path(__file__).parent
N='{http://schemas.android.com/apk/res/android}'
info=ET.parse(root/'res/xml/habit_widget_info.xml').getroot()
assert info.get(N+'initialLayout')=='@layout/habit_widget'
assert info.get(N+'previewLayout')=='@layout/habit_widget_preview'
assert info.get(N+'previewImage')=='@drawable/widget_preview_image'
layout=ET.parse(root/'res/layout/habit_widget_preview.xml').getroot()
texts=[e.get(N+'text') for e in layout.iter() if e.get(N+'text')]
assert all(texts.count(t)==1 for t in ('4/7','Örnek','Kitap','Arapça','Yürüyüş','4/4','2/4','0/4'))
assert texts.count('✓')==6
assert 'Güncel bilgi için aç' not in texts
assert len([e for e in layout.iter() if (e.get(N+'id') or '').startswith('@+id/picker_preview_row_')])==3
assert not any(e.get(N+'onClick') or e.get(N+'clickable')=='true' for e in layout.iter())
assert len([e for e in layout.iter() if e.get(N+'src')=='@drawable/widget_preview_flame_filled'])==1
assert len([e for e in layout.iter() if e.get(N+'src')=='@drawable/widget_preview_flame_hollow'])==2
image=(root/'res/drawable-nodpi/widget_preview_image.png').read_bytes()
assert image[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',image[16:24])==(720,312) and len(image)<100_000
java=(root/'src/dev/cisey/fourseven/pilot/WidgetPreview.java').read_text(encoding='utf8')
assert 'WidgetStore.' not in java and 'R.layout.habit_widget_preview' in java
assert 'Build.VERSION.SDK_INT<35' in java and 'RETRY_MS=60*60*1000L' in java
manifest=ET.parse(root/'AndroidManifest.xml').getroot()
assert not manifest.findall('uses-permission')
print('PASS dedicated 3-row synthetic picker preview, six marks, filled/hollow flame, <=100 KB legacy image, API35 fallback, no user data or permissions')
