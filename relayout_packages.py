from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree
from PIL import Image, ImageDraw, ImageFont

out=Path(__file__).parent
W,H=2100,1280
def X(x): return x+300 if x>=900 else x
mx=Element('mxfile',{'host':'app.diagrams.net','type':'device'})
dg=SubElement(mx,'diagram',{'id':'domain-relayout','name':'Mô hình lĩnh vực - 4 gói'})
model=SubElement(dg,'mxGraphModel',{'dx':str(W),'dy':str(H),'grid':'1','gridSize':'10','page':'1','pageScale':'1','pageWidth':str(W),'pageHeight':str(H),'math':'0','shadow':'0'})
root=SubElement(model,'root');SubElement(root,'mxCell',{'id':'0'});SubElement(root,'mxCell',{'id':'1','parent':'0'})
im=Image.new('RGB',(W,H),'white');dr=ImageDraw.Draw(im)
regular=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16)
tabfont=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',17)

def cell(i,v,x,y,w,h,style):
 c=SubElement(root,'mxCell',{'id':i,'value':v.replace('\n','<br>'),'style':style,'vertex':'1','parent':'1'})
 SubElement(c,'mxGeometry',{'x':str(x),'y':str(y),'width':str(w),'height':str(h),'as':'geometry'})
def write_center(v,x,y,w,h,f):
 lines=v.split('\n');lh=19; yy=y+(h-lh*len(lines))/2
 for t in lines:
  bb=dr.textbbox((0,0),t,font=f);dr.text((x+(w-(bb[2]-bb[0]))/2,yy),t,font=f,fill='black');yy+=lh
def pkg(i,v,x,y,w,h):
 x=X(x)
 cell('pkg'+i,'',x,y+42,w,h-42,'rounded=0;fillColor=none;strokeColor=#000000;strokeWidth=2;')
 cell('tab'+i,v,x,y,190,42,'rounded=0;fillColor=#ffffff;strokeColor=#000000;strokeWidth=2;fontFamily=Arial;fontSize=17;fontStyle=1;align=center;verticalAlign=middle;')
 dr.rectangle((x,y+42,x+w,y+h),outline='black',width=2);dr.rectangle((x,y,x+190,y+42),fill='white',outline='black',width=2)
 write_center(v,x,y,190,42,tabfont)
def node(i,v,x,y,w=190,h=62):
 x=X(x)
 cell(i,v,x,y,w,h,'rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1;fontFamily=Arial;fontSize=16;fontStyle=1;align=center;verticalAlign=middle;')
 nodes.append((v,x,y,w,h))
def edge(i,pts,label='',lx=0,ly=0):
 pts=[(X(x),y) for x,y in pts]
 lx=X(lx)
 c=SubElement(root,'mxCell',{'id':'e'+str(i),'value':'','style':'endArrow=none;html=1;rounded=0;strokeColor=#000000;strokeWidth=1;','edge':'1','parent':'1'})
 g=SubElement(c,'mxGeometry',{'relative':'1','as':'geometry'})
 SubElement(g,'mxPoint',{'x':str(pts[0][0]),'y':str(pts[0][1]),'as':'sourcePoint'})
 SubElement(g,'mxPoint',{'x':str(pts[-1][0]),'y':str(pts[-1][1]),'as':'targetPoint'})
 arr=SubElement(g,'Array',{'as':'points'})
 for x,y in pts[1:-1]:SubElement(arr,'mxPoint',{'x':str(x),'y':str(y)})
 dr.line(pts,fill='black',width=2)
 if label:
  w=max(80,len(label)*8);cell('l'+str(i),label,lx,ly,w,25,'text;html=1;strokeColor=none;fillColor=#ffffff;align=center;verticalAlign=middle;fontFamily=Arial;fontSize=15;')
  labels.append((label,lx,ly,w,25))

for x in range(0,W,10):dr.line((x,0,x,H),fill='#f5f5f5')
for y in range(0,H,10):dr.line((0,y,W,y),fill='#f5f5f5')
for x in range(0,W,100):dr.line((x,0,x,H),fill='#e9e9e9')
for y in range(0,H,100):dr.line((0,y,W,y),fill='#e9e9e9')

pkg('1','Đơn hàng',30,30,840,550)
pkg('2','Vận chuyển',930,30,840,550)
pkg('3','Hậu mãi',30,650,840,580)
pkg('4','Thanh toán',930,650,840,580)

nodes=[];labels=[]
node('customer','Khách hàng',95,140)
node('order','Đơn hàng',380,240,200,160)
node('detail','Chi tiết đơn hàng',380,435,200,70)
node('dispatcher','Nhân viên\nđiều phối',985,140)
node('assignment','Phân công\nvận chuyển',1260,140,205,70)
node('handoff','Bàn giao',1535,140)
node('carrier','Đơn vị vận chuyển',1260,300,205)
node('status','Trạng thái giao hàng',1260,455,205)
node('support','CSKH',95,760)
node('complaint','Đơn khiếu nại',360,760,205)
node('handler','Nhân viên xử lý',635,760)
node('return','Yêu cầu trả hàng',140,1030,205)
node('refundrequest','Yêu cầu hoàn tiền',500,1030,205)
node('accountant','Kế toán',985,760)
node('payment','Giao dịch thanh toán',1260,760,205)
node('reconcile','Đối soát',1535,760)
node('refund','Giao dịch hoàn tiền',1260,1030,205)
node('gateway','Cổng thanh toán',1535,1030)

# Local associations and key cross-package associations, routed in open gutters.
E=[
 ([(285,171),(380,171),(380,305)],'Tạo',305,190),
 ([(480,400),(480,435)],'1..*',480,407),
 ([(1175,171),(1260,171)],'Xử lý',1180,138),
 ([(1465,175),(1535,175)],'Ghi nhận bàn giao',1470,139),
 ([(1362,210),(1362,300)],'chỉ định',1360,243),
 ([(1362,362),(1362,455)],'Cập nhật',1360,394),
 ([(460,822),(460,975),(243,975),(243,1030)],'Tạo',290,940),
 ([(565,792),(635,792)],'Xử lý',572,760),
 ([(197,822),(197,915),(460,915),(460,822)],'Duyệt',290,878),
 ([(1080,792),(1260,792)],'Quản lý',1130,760),
 ([(1465,792),(1535,792)],'Được đối soát',1465,758),
 ([(1362,822),(1362,1030)],'Được thanh toán',1365,914),
 ([(1465,1060),(1535,1060)],'Thanh toán',1468,1028),
 ([(705,1060),(1260,1060)],'Kích hoạt',875,1026),
 ([(580,285),(900,285),(900,792),(1260,792)],'Thanh toán',710,250),
 ([(580,320),(950,320),(950,1060),(1260,1060)],'',715,272),
 ([(580,355),(1000,355),(1000,332),(1260,332)],'Phân công',710,326),
 ([(580,390),(1050,390),(1050,486),(1260,486)],'',710,455),
 ([(480,400),(480,620),(243,620),(243,1030)],'Kích hoạt',275,588),
 ([(480,400),(480,625),(462,625),(462,760)],'',480,630),
 ([(1362,362),(1362,620),(735,620),(735,760)],'Xác thực',1010,586),
]
for i,(pts,label,lx,ly) in enumerate(E,1):edge(i,pts,label,lx,ly)

# Repaint nodes on top of connectors, then labels on top of lines.
for v,x,y,w,h in nodes:
 dr.rectangle((x,y,x+w,y+h),fill='white',outline='black',width=2);write_center(v,x,y,w,h,bold)
for v,x,y,w,h in labels:
 dr.rectangle((x,y,x+w,y+h),fill='white');write_center(v,x,y,w,h,regular)

drawio=out/'mo-hinh-linh-vuc-phan-goi-bo-cuc-moi.drawio'
png=out/'mo-hinh-linh-vuc-phan-goi-bo-cuc-moi.png'
ElementTree(mx).write(drawio,encoding='utf-8',xml_declaration=True)
im.save(png)
print(drawio);print(png)
