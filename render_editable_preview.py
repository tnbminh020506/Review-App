from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import re

base = Path(__file__).parent
src = base / 'mo-hinh-linh-vuc-phan-goi-editable.drawio'
dst = base / 'mo-hinh-linh-vuc-phan-goi-editable.png'
root = ET.parse(src).getroot()
cells = root.findall('.//mxCell')
im = Image.new('RGB', (1633,1080), 'white')
d = ImageDraw.Draw(im)
for x in range(0,1633,10): d.line((x,0,x,1080), fill='#f3f3f3')
for y in range(0,1080,10): d.line((0,y,1633,y), fill='#f3f3f3')
for x in range(0,1633,100): d.line((x,0,x,1080), fill='#e9e9e9')
for y in range(0,1080,100): d.line((0,y,1633,y), fill='#e9e9e9')
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)
bold = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 13)
tabfont = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 14)

def geom(c):
 g=c.find('mxGeometry');return tuple(float(g.get(k,0)) for k in ('x','y','width','height'))
def text_box(c, f, fill='white'):
 x,y,w,h=geom(c);d.rectangle((x,y,x+w,y+h),fill=fill,outline='black',width=1)
 lines=re.sub(r'<br\s*/?>','\n',c.get('value','')).split('\n')
 lineh=15; yy=y+(h-lineh*len(lines))/2
 for t in lines:
  bb=d.textbbox((0,0),t,font=f);d.text((x+(w-(bb[2]-bb[0]))/2,yy),t,font=f,fill='black');yy+=lineh

for c in cells:
 if c.get('id','').startswith('pkg'):
  x,y,w,h=geom(c);d.rectangle((x,y,x+w,y+h),outline='black',width=2)
for c in cells:
 if c.get('id','').startswith('edge'):
  g=c.find('mxGeometry');points=[]
  p=g.find("mxPoint[@as='sourcePoint']");points.append((float(p.get('x')),float(p.get('y'))))
  a=g.find('Array')
  if a is not None:points.extend((float(p.get('x')),float(p.get('y'))) for p in a)
  p=g.find("mxPoint[@as='targetPoint']");points.append((float(p.get('x')),float(p.get('y'))))
  d.line(points,fill='black',width=1)
for c in cells:
 if c.get('id','').startswith('tab'):text_box(c,tabfont)
for c in cells:
 if c.get('id') in {'0','1'} or c.get('id','').startswith(('pkg','edge','tab','label')):continue
 if c.get('vertex')=='1':text_box(c,bold)
for c in cells:
 if c.get('id','').startswith('label'):
  x,y,w,h=geom(c);t=re.sub(r'<br\s*/?>','\n',c.get('value',''))
  bb=d.multiline_textbbox((0,0),t,font=font,align='center');tw=bb[2]-bb[0];th=bb[3]-bb[1]
  d.rectangle((x+(w-tw)/2-2,y+(h-th)/2-2,x+(w+tw)/2+2,y+(h+th)/2+2),fill='white')
  d.multiline_text((x+(w-tw)/2,y+(h-th)/2),t,font=font,fill='black',align='center')
im.save(dst)
print(dst)
