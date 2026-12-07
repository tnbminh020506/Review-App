from pathlib import Path
from base64 import b64encode
from xml.etree.ElementTree import Element, SubElement, ElementTree

source = Path(r'C:\Users\Admin\AppData\Local\Temp\codex-clipboard-a00a8c3f-a937-4693-8909-c5c568d08bff.png')
target = Path(__file__).with_name('mo-hinh-linh-vuc-phan-goi.drawio')
image = b64encode(source.read_bytes()).decode('ascii')

mxfile = Element('mxfile', {'host': 'app.diagrams.net', 'type': 'device'})
diagram = SubElement(mxfile, 'diagram', {'name': 'Mô hình lĩnh vực phân gói', 'id': 'domain-packages'})
model = SubElement(diagram, 'mxGraphModel', {'dx': '1633', 'dy': '1080', 'grid': '1', 'gridSize': '10', 'page': '1', 'pageScale': '1', 'pageWidth': '1700', 'pageHeight': '1120', 'math': '0', 'shadow': '0'})
root = SubElement(model, 'root')
SubElement(root, 'mxCell', {'id': '0'})
SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
base = SubElement(root, 'mxCell', {'id': 'source', 'value': '', 'style': f'shape=image;image=data:image/png;base64,{image};aspect=fixed;imageAspect=1;imageBackground=none;', 'vertex': '1', 'parent': '1', 'locked': '1'})
SubElement(base, 'mxGeometry', {'x': '0', 'y': '0', 'width': '1633', 'height': '1080', 'as': 'geometry'})

# Package tabs follow the plain UML template in the supplied example. Frames
# remain transparent so every label and connection in the original stays visible.
packages = [
    ('Vận chuyển', 10, 165, 790, 875, 155),
    ('Đơn hàng', 805, 665, 450, 225, 130),
    ('Thanh toán', 795, 5, 830, 650, 155),
    ('Hậu mãi', 835, 265, 525, 750, 130),
]
for index, (name, x, y, w, h, tab_w) in enumerate(packages, 1):
    frame = SubElement(root, 'mxCell', {'id': f'package-{index}', 'value': '', 'style': 'rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#000000;strokeWidth=2;', 'vertex': '1', 'parent': '1'})
    SubElement(frame, 'mxGeometry', {'x': str(x), 'y': str(y + 35), 'width': str(w), 'height': str(h - 35), 'as': 'geometry'})
    tab = SubElement(root, 'mxCell', {'id': f'package-tab-{index}', 'value': name, 'style': 'rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=2;fontFamily=Arial;fontSize=14;fontStyle=1;align=center;verticalAlign=middle;', 'vertex': '1', 'parent': '1'})
    SubElement(tab, 'mxGeometry', {'x': str(x), 'y': str(y), 'width': str(tab_w), 'height': '35', 'as': 'geometry'})

ElementTree(mxfile).write(target, encoding='utf-8', xml_declaration=True)
print(target)
