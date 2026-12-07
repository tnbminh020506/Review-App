from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

out = Path(__file__).with_name('mo-hinh-linh-vuc-phan-goi-editable.drawio')
mx = Element('mxfile', {'host':'app.diagrams.net','type':'device'})
d = SubElement(mx,'diagram',{'id':'domain-editable','name':'Mô hình lĩnh vực phân gói'})
m = SubElement(d,'mxGraphModel',{'dx':'1633','dy':'1080','grid':'1','gridSize':'10','page':'1','pageScale':'1','pageWidth':'1700','pageHeight':'1120','math':'0','shadow':'0'})
r=SubElement(m,'root'); SubElement(r,'mxCell',{'id':'0'});SubElement(r,'mxCell',{'id':'1','parent':'0'})
def vertex(i,v,x,y,w,h,style):
 c=SubElement(r,'mxCell',{'id':i,'value':v,'style':style,'vertex':'1','parent':'1'})
 SubElement(c,'mxGeometry',{'x':str(x),'y':str(y),'width':str(w),'height':str(h),'as':'geometry'})
def line(i,pts):
 c=SubElement(r,'mxCell',{'id':i,'value':'','style':'endArrow=none;html=1;rounded=0;strokeColor=#000000;strokeWidth=1;','edge':'1','parent':'1'})
 g=SubElement(c,'mxGeometry',{'relative':'1','as':'geometry'})
 SubElement(g,'mxPoint',{'x':str(pts[0][0]),'y':str(pts[0][1]),'as':'sourcePoint'})
 SubElement(g,'mxPoint',{'x':str(pts[-1][0]),'y':str(pts[-1][1]),'as':'targetPoint'})
 a=SubElement(g,'Array',{'as':'points'})
 for x,y in pts[1:-1]:SubElement(a,'mxPoint',{'x':str(x),'y':str(y)})
def label(i,v,x,y,w=130,h=22):vertex(i,v,x,y,w,h,'text;html=1;strokeColor=none;fillColor=#ffffff;align=center;verticalAlign=middle;whiteSpace=wrap;fontFamily=Arial;fontSize=12;')

# Transparent UML package frames behind the original diagram elements.
for i,(name,x,y,w,h,tw) in enumerate([
 ('Vận chuyển',8,160,795,880,150),('Đơn hàng',800,660,460,230,125),
 ('Thanh toán',795,5,830,650,150),('Hậu mãi',835,265,530,750,125)],1):
 vertex(f'pkg{i}','',x,y+35,w,h-35,'rounded=0;fillColor=none;strokeColor=#000000;strokeWidth=2;')
 vertex(f'tab{i}',name,x,y,tw,35,'rounded=0;fillColor=#ffffff;strokeColor=#000000;strokeWidth=2;fontFamily=Arial;fontSize=14;fontStyle=1;align=center;verticalAlign=middle;')

box='rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=1;fontFamily=Arial;fontSize=13;fontStyle=1;align=center;verticalAlign=middle;'
nodes=[
 ('handoff','Bàn giao',316,176,135,59),('dispatcher','Nhân viên<br>điều phối',24,358,142,59),
 ('assignment','Phân công<br>vận chuyển',315,363,139,59),('carrier','Đơn vị vận chuyển',317,659,141,57),
 ('status','Trạng thái giao hàng',315,984,145,58),('payment','Giao dịch thanh toán',808,91,160,68),
 ('reconcile','Đối soát',1098,10,140,59),('accountant','Kế toán',1194,176,118,36),
 ('support','CSKH',879,276,141,60),('complaint','Đơn khiếu nại',879,405,141,67),
 ('refundrequest','Yêu Cầu<br>Hoàn Tiền',1206,346,94,54),('refund','Giao Dịch<br>Hoàn Tiền',1414,457,92,35),
 ('gateway','Cổng thanh toán',1403,574,115,36),('handler','Nhân viên xử lý',879,556,141,59),
 ('order','Đơn hàng',879,674,141,59),('customer','Khách hàng',1075,756,141,59),
 ('detail','Chi tiết đơn hàng',879,808,141,60),('return','Yêu cầu trả hàng',852,910,141,60)]
for n,v,x,y,w,h in nodes:vertex(n,v,x,y,w,h,box)

# Orthogonal routes follow the source diagram's visible connections.
routes=[
 [(383,235),(383,363)],[(166,387),(315,387)],[(385,422),(385,659)],
 [(386,716),(386,984)],[(454,391),(692,391),(692,702),(879,702)],
 [(458,686),(808,686),(808,123)],[(551,123),(808,123)],
 [(968,123),(1148,123),(1148,69)],[(1239,69),(1239,176)],
 [(968,132),(1194,132),(1194,194)],[(849,159),(849,674)],
 [(862,159),(862,586),(879,586)],[(950,336),(950,405)],
 [(950,472),(1160,472),(1160,756)],[(1020,305),(1318,305),(1318,346)],
 [(1253,212),(1253,346)],[(1312,194),(1552,194),(1552,112),(1620,112),(1620,350),(1506,350),(1506,457)],
 [(1253,400),(1253,702),(1020,702)],[(1459,492),(1459,574)],
 [(950,615),(950,674)],[(950,733),(950,808)],[(950,868),(950,910)],
 [(1075,786),(1020,786),(1020,702)],[(1020,702),(1277,702),(1277,930),(993,930)],
 [(993,940),(1318,940),(1318,370),(1300,370)],[(879,940),(802,940),(802,716),(879,716)],
 [(879,695),(732,695),(732,586),(879,586)],[(458,1005),(803,1005),(803,586),(879,586)],
 [(460,1005),(460,1012),(802,1012),(802,716),(879,716)],
 [(1020,586),(1147,586),(1147,756)],[(1020,704),(1075,704),(1075,786)],
 [(1206,367),(1158,367),(1158,472),(1020,472)],
 [(879,422),(804,422),(804,702),(879,702)],
 [(879,320),(879,247),(1318,247),(1318,346)]
]
for i,p in enumerate(routes,1):line(f'edge{i}',p)

texts=[
 ('Ghi nhận bàn giao',330,290,110),('Xử lý',220,382,60),('chỉ định',350,526,70),
 ('Cập nhật',352,941,70),('Phân công',646,465,80),('Xác thực',520,321,75),
 ('Xác thực',748,291,70),('Được đối soát',1015,105,100),('Thực hiện',1169,116,90),
 ('Quản lý',1070,177,70),('Được thanh toán',786,207,100),('Tạo',1205,244,50),
 ('Duyệt',932,354,50),('Tiếp nhận',1215,282,80),('Tạo',1105,507,50),
 ('Xử lý',934,628,55),('Làm việc',1055,588,72),('Kích hoạt',1226,553,80),
 ('Kích hoạt',1095,907,80),('Thanh toán',1410,515,90),('khởi tạo<br>giao dịch',1512,92,90),
 ('1',388,642,20),('1',460,652,20),('1',871,663,20),('1',942,788,20),
 ('1..*',946,793,40),('0..*',1430,494,42),('0..1',1523,559,42),
 ('0..*',1220,401,42),('0..*',998,361,42),('0..*',1002,465,42),
 ('0..*',390,345,42),('0..*',462,360,42),('0..*',392,236,42),
 ('0..*',780,105,42),('0..*',782,129,42),('0..*',1135,67,42),
 ('0..*',1220,68,42),('1',967,110,20),('1',1198,156,20),
 ('1',941,342,20),('1',945,630,20),('1',1063,747,20),
 ('1',1252,332,20),('1',1252,210,20),('0..*',1230,671,42)
]
for i,(v,x,y,w) in enumerate(texts,1):label(f'label{i}',v,x,y,w)
ElementTree(mx).write(out,encoding='utf-8',xml_declaration=True)
print(out)
