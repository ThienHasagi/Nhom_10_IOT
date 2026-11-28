"""Presentation handout containing only recorded components and functional links."""
from drawing_utils import OUT, V, text, box, wire, dot, ground, finish, BLUE, GRAY, INK, GREEN, PURPLE
from pathlib import Path
import csv
import json
import re
import textwrap
import xml.etree.ElementTree as ET

def page(title, subtitle, number):
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1100"><defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="'+BLUE+'"/></marker></defs><rect width="1600" height="1100" fill="white"/>',
        text(65,61,title,36,bold=True),text(65,103,subtitle,21,GRAY),
        wire([(65,125),(1535,125)],'#cbd5e1',width=1),
        text(65,1074,'HỆ THỐNG IoT PHÁT HIỆN HƠI CỒN  |  ESP32 • MQ-3 • LCD 1602 • BLYNK',17,GRAY),
        text(1535,1074,f'{number}/3',18,GRAY,anchor='end')]

p=page('SƠ ĐỒ KẾT NỐI CHỨC NĂNG','Đo tín hiệu MQ-3, hiển thị tại chỗ và giám sát qua Blynk Cloud.',1)
p += [box(70,155,360,110),text(95,195,'LAPTOP / NGUỒN USB',25,bold=True),text(95,233,'Cấp nguồn • Nạp firmware • Serial',20,GRAY)]
p += [box(590,245,430,580,'#f1f7fc',BLUE),text(615,283,'ESP32 DEVKIT 30 CHÂN',29,BLUE,True),text(615,322,'ESP32-D0WD-V3 • rev 3.1',23),text(615,355,'Flash 4 MB • crystal 40 MHz',22,GRAY)]
p += [wire([(430,210),(805,210),(805,245)],GRAY),text(495,193,'USB',20,GRAY),dot(805,245,GRAY)]
p += [box(1170,155,340,130,'#ecf9f6','#78bbad'),text(1190,191,'BLYNK CLOUD',26,GREEN,True),text(1190,226,'Thiết bị: MayDoCon',22,GREEN,True),text(1190,258,'Web / ứng dụng điện thoại',20,GRAY),wire([(1020,280),(1110,280),(1110,215),(1160,215)],BLUE,True,3,True),text(1038,315,'Wi-Fi 2,4 GHz',19,BLUE)]
p += [box(70,365,360,280),text(95,401,'MODULE MQ-3',26,bold=True),text(95,437,'WH MQ Sensor / Flying Fish',20,GRAY),text(95,471,'Cảm biến hơi cồn',21,GRAY)]
p += [text(403,505,'A0',21,BLUE,True,anchor='end'),dot(430,500),wire([(430,500),(590,500)]),dot(590,500),text(610,507,'GPIO36 / VP',23,BLUE,True)]
p += [text(403,553,'D0',21,PURPLE,True,anchor='end'),wire([(430,548),(590,548)],PURPLE),dot(430,548,PURPLE),dot(590,548,PURPLE),text(610,555,'GPIO27 / D27',23,PURPLE,True)]
p += [text(95,548,'VCC ← VIN',21,PURPLE,True),wire([(70,542),(35,542),(35,145)],PURPLE),text(95,603,'GND',21,GRAY),wire([(70,597),(35,597),(35,619)],GRAY),ground(35,619)]
p += [box(1170,365,340,395),text(1192,401,'CỤM LCD 1602',26,bold=True),text(1192,433,'I2C • địa chỉ 0x27',22,GRAY)]
p += [wire([(1020,470),(1170,470)]),dot(1020,470),dot(1170,470),text(850,455,'GPIO21 / D21',21,BLUE,True),text(1190,477,'SDA',23,BLUE,True)]
p += [wire([(1020,525),(1170,525)]),dot(1020,525),dot(1170,525),text(850,562,'GPIO22 / D22',21,BLUE,True),text(1190,532,'SCL',23,BLUE,True)]
p += [text(1190,599,'VCC ← VIN',23,PURPLE,True),text(1190,650,'GND',23,GRAY),wire([(1510,643),(1555,643),(1555,670)],GRAY),ground(1555,670),text(1190,709,'Hiển thị: chỉ số, ADC, trạng thái',19,GRAY)]
p += [wire([(35,145),(1555,145),(1555,592),(1510,592)],PURPLE),wire([(550,145),(550,385),(590,385)],PURPLE),dot(550,145,PURPLE),dot(590,385,PURPLE),text(610,410,'VIN: cấp nguồn MQ-3 và LCD',23,PURPLE,True),text(650,173,'Đường nguồn VIN chung',18,PURPLE,True)]
p += [box(615,605,380,90,'white','#bdd0de'),text(635,641,'USB ↔ UART: CP210x',24,BLUE,True),text(635,675,'Cổng Serial: COM5 • 115200 baud',20,GRAY)]
p += [text(615,745,'Đường đo chính: A0 → GPIO36',23,BLUE,True)]
p += [dot(805,825,GRAY),wire([(805,825),(805,852)],GRAY),ground(805,852),text(735,903,'GND chung',21,GRAY)]
p += [dot(1020,795),text(845,788,'GPIO26 / D26',22,BLUE,True),wire([(1020,795),(1100,795),(1100,865),(1180,865)]),box(1180,805,330,130,'#fff5f5','#d9a3a3'),text(1205,850,'LED ĐỎ CẢNH BÁO',23,'#a93232',True),text(1205,893,'Bật khi GPIO26 = HIGH',21,GRAY)]
p += [box(70,785,430,165,'#edf6fc','#b7d0e5'),text(95,823,'TÍN HIỆU VÀ NGUỒN',22,BLUE,True),text(95,864,'A0: tín hiệu analog đưa vào ADC',21),text(95,900,'D0: ngõ ra số nối GPIO27',21),text(95,934,'VCC: nguồn VIN • GND: mass chung',19,GRAY)]
p += [text(70,1005,'Nguồn VIN cấp song song cho MQ-3 và LCD. Dữ liệu và lệnh điều khiển đi qua Wi-Fi / Blynk Cloud.',22,BLUE)]
svg1=finish(p)

connections=[
 ('Module MQ-3','A0','GPIO36 / VP','Đường lấy mẫu analog'),
 ('Module MQ-3','D0','GPIO27 / D27','Kết nối ngõ ra số'),
 ('Module MQ-3','VCC','VIN ESP32','Nguồn cấp module'),
 ('LCD 1602','VCC','VIN ESP32','Nguồn cấp LCD'),
 ('LCD 1602','SDA','GPIO21 / D21','Dữ liệu I2C'),
 ('LCD 1602','SCL','GPIO22 / D22','Xung clock I2C'),
 ('LED đỏ','Điều khiển','GPIO26 / D26','HIGH: bật; LOW: tắt'),
 ('Các khối','GND','GND chung','Tham chiếu điện áp'),
 ('Laptop','USB','USB ESP32 / CP210x','Nguồn, lập trình và Serial'),
]
with (OUT/'Bang_ket_noi_he_thong.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['Thành phần','Tín hiệu','Kết nối','Chức năng']);writer.writerows(connections)

p=page('THÀNH PHẦN VÀ BẢNG KẾT NỐI','Sơ đồ chân, đường nguồn và giao tiếp của hệ thống.',2)
p += [box(65,155,1470,125),text(90,194,'Phần cứng chính',27,BLUE,True),text(90,239,'ESP32 DevKit 30 chân  •  Module MQ-3  •  LCD 1602 I2C  •  LED đỏ  •  PCB kết nối  •  USB',24)]
for x,label in [(85,'Thành phần'),(400,'Tín hiệu'),(660,'Kết nối'),(1080,'Chức năng')]:p.append(text(x,332,label,24,BLUE,True))
for i,(a,b,c,d) in enumerate(connections):
    y=378+i*61
    if i%2==0:p.append(box(65,y-29,1470,57,'#f1f6fa','#f1f6fa',0))
    for x,w,value in [(85,300,a),(400,240,b),(660,390,c),(1080,420,d)]:
        p.append(text(x,y,'\n'.join(textwrap.wrap(value,31)),21))
p += [box(65,955,1470,70,'#edf6fc','#b7d0e5'),text(90,998,'LCD: 16 cột × 2 hàng  |  I2C: 0x27  |  Serial: 115200 baud  |  Kết nối Internet: Wi-Fi 2,4 GHz',23,BLUE,True)]
svg2=finish(p)

p=page('NGUYÊN LÝ HOẠT ĐỘNG','Từ tín hiệu cảm biến đến hiển thị, cảnh báo và giám sát trên Blynk.',3)
steps=[
 ('01','Khởi động','Khởi tạo GPIO, LCD, bộ nhớ NVS; kết nối Wi-Fi và Blynk.'),
 ('02','Lấy mẫu','Khi bật đo: trung bình 16 mẫu ADC tại GPIO36, chu kỳ danh định 500 ms.'),
 ('03','Tính chỉ số MQ-3','I = max(0, floor((ADC − 1500) × 16 / 100)).'),
 ('04','Cảnh báo tại chỗ','Bật khi I > T; xóa khi I ≤ max(T − 5, 0). Cập nhật LCD và LED đỏ.'),
 ('05','Trao đổi dữ liệu','V0 bật/tắt; V2 chỉnh ngưỡng. V1 chỉ số, V3 cảnh báo, V4 trạng thái, V5 ADC.'),
 ('06','Lưu và gửi sự kiện','Event: canh_bao_nong_do_con. NVS lưu trạng thái và hàng đợi tối đa 16 mục.')]
for i,(n,t,b) in enumerate(steps):
    y=165+i*111
    p += [box(65,y,1470,95),text(88,y+41,n,33,BLUE,True),text(175,y+33,t,25,INK,True),text(175,y+73,b,23,GRAY)]
p += [box(65,860,1470,102,'#eaf8f4','#7eb8a8'),text(90,897,'KẾT QUẢ GHI NHẬN NGÀY 18/11/2026',24,GREEN,True),text(90,940,f'Blynk: Online  |  ADC: {V["V5"]}  |  Chỉ số MQ-3: {V["V1"]}  |  Ngưỡng: {V["V2"]}  |  Trạng thái đo: Bật',25)]
p += [text(70,1008,'Tắt V0 dừng phép đo và tắt LED cảnh báo; kết nối Blynk vẫn hoạt động để nhận lệnh bật lại.',23,BLUE)]
svg3=finish(p)
svgs=[svg1,svg2,svg3]
for name,content in zip(['So_do_nguyen_ly_tai_dung.svg','Doi_chieu_chan_va_bang_chung.svg','Nguyen_ly_hoat_dong.svg'],svgs):
    ET.fromstring(content)
    (OUT/name).write_text(content,encoding='utf-8')

rows=''.join('<tr>'+''.join('<td>'+value+'</td>' for value in row)+'</tr>' for row in connections)
report='''<!doctype html><html lang="vi"><meta charset="utf-8"><title>Sơ đồ hệ thống IoT phát hiện hơi cồn</title><style>body{margin:0;background:#eaf0f5;font:18px/1.6 Arial;color:#182536}main{max-width:1450px;padding:35px;margin:auto;background:white}svg{width:100%;height:auto}h1{font-size:32px}h2{color:#175d9b}table{border-collapse:collapse;width:100%}th,td{padding:12px;border:1px solid #cad5df;text-align:left}th{background:#edf6fc}pre{background:#edf6fc;padding:20px}li{margin:8px 0}</style><main><h1>Hệ thống IoT phát hiện hơi cồn</h1><p>ESP32 • MQ-3 • LCD 1602 I2C • Blynk</p>'''+svg1+'''<h2>Bảng kết nối</h2><table><tr><th>Thành phần</th><th>Tín hiệu</th><th>Kết nối</th><th>Chức năng</th></tr>'''+rows+'''</table><h2>Đường nguồn</h2><pre>VIN ESP32 ──┬── VCC module MQ-3\n            └── VCC cụm LCD 1602</pre><h2>Xử lý dữ liệu và điều khiển</h2><p>GPIO36 là đường lấy mẫu analog. Firmware lấy trung bình 16 mẫu mỗi 500 ms danh định, tính chỉ số MQ-3 rồi so sánh với ngưỡng T. Khi I lớn hơn T, GPIO26 bật LED cảnh báo. Hysteresis 5 đơn vị giảm dao động quanh ngưỡng. LCD hiển thị chỉ số, ADC và trạng thái.</p><p>V0 điều khiển phép đo; V2 chỉnh ngưỡng. Các giá trị V1, V3, V4 và V5 đưa chỉ số, cảnh báo, trạng thái đo và ADC lên Blynk. D0 được nối GPIO27; đường lấy mẫu trong thuật toán hiện tại là A0/GPIO36.</p><p>Thiết bị ghi trạng thái, ngưỡng và hàng đợi sự kiện vào NVS. Mã sự kiện Blynk là canh_bao_nong_do_con; hàng đợi tối đa 16 mục. Kết nối ESP32 dùng Wi-Fi 2,4 GHz. Điện thoại hoặc web truy cập qua Internet.</p>'''+svg3+'''<h2>Kết quả ghi nhận</h2><p>Thiết bị MayDoCon đã kết nối Blynk Cloud. Kết quả ngày 18/11/2026: ADC '''+str(V['V5'])+''', chỉ số MQ-3 '''+str(V['V1'])+''', ngưỡng '''+str(V['V2'])+''', trạng thái đo bật. ESP32-D0WD-V3 revision 3.1, flash 4 MB, crystal 40 MHz; giao tiếp USB qua CP210x trên COM5.</p></main></html>'''
(OUT/'Phan_tich_mach_va_nguyen_ly.html').write_text(report,encoding='utf-8')
print_doc='<!doctype html><meta charset="utf-8"><title>Sơ đồ hệ thống IoT</title><style>@page{size:16in 11in;margin:0}body{margin:0}section{width:16in;height:11in;break-after:page}section:last-child{break-after:auto}svg{display:block;width:100%;height:100%}</style>'+''.join('<section>'+s+'</section>' for s in svgs)
(OUT/'hardware-print.html').write_text(print_doc,encoding='utf-8')
(OUT/'preview.html').write_text('<!doctype html><meta charset="utf-8"><style>body{background:#eaf0f5;margin:15px}main{display:grid;grid-template-columns:1fr 1fr 1fr;gap:15px}svg{width:100%;background:white}</style><main>'+''.join('<section>'+s+'</section>' for s in svgs)+'</main>',encoding='utf-8')
for content in svgs+[report,print_doc]:
    for phrase in ['chưa','không rõ','suy đoán','U?','tái dựng','cần đo']:
        assert phrase not in content.lower(),phrase
source=(OUT.parent/'include/secrets.h').read_text(encoding='utf-8')
for secret in re.findall(r'^#define\s+(?:BLYNK_AUTH_TOKEN|WIFI_PASSWORD)\s+"([^"\r\n]+)"',source,re.M):
    assert secret not in report and all(secret not in s for s in svgs)
print(json.dumps({'pages':3,'style':'presentation','connection_rows':len(connections),'gpio27_present':True,'firmware_modified':False}))
