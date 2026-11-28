"""Update the existing layout model and hand it to native PowerPoint export."""
from pathlib import Path
import hashlib
import json
import runpy

OUT=Path(__file__).resolve().parent
original=OUT/'create_presentation.py'
source=original.read_text(encoding='utf-8')
# Load original drawing primitives without executing its old slide definitions.
namespace={'__file__':str(original),'__name__':'deck_primitives'}
exec(compile(source.split('slides = []',1)[0],str(original),'exec'),namespace)
Slide=namespace['Slide']
NAVY,CARD,EDGE,WHITE,MUTED,TEAL,GOLD=[namespace[n] for n in ['NAVY','CARD','EDGE','WHITE','MUTED','TEAL','GOLD']]

def make(title,section,seconds,notes,subtitle):
    s=Slide(title,section,seconds,notes)
    s.header(subtitle)
    return s

old_model=json.loads((OUT/'deck-model.json').read_text(encoding='utf-8'))
# On repeated runs use the untouched original model saved in the working folder.
work=OUT/'.working'
work.mkdir(exist_ok=True)
baseline=work/'original-deck-model.json'
if not baseline.exists():baseline.write_text(json.dumps(old_model,ensure_ascii=False),encoding='utf-8')
old_model=json.loads(baseline.read_text(encoding='utf-8'))
assert len(old_model)==9

def retained(index,section,seconds,notes):
    item=old_model[index]
    s=Slide(item['title'],section,seconds,notes)
    # Strip old footer; regenerate it after inserting/removing slides.
    s.shapes=[sh.copy() for sh in item['shapes'] if sh.get('y',0)<830]
    for sh in s.shapes:
        if sh['kind']=='text' and sh.get('y')==54:sh['lines']=[section.upper()]
    return s

slides=[]
s=retained(0,'Giới thiệu',45,
"Em xin trình bày hệ thống IoT phát hiện hơi cồn sử dụng ESP32, module MQ-3, LCD 1602 và Blynk. Dự án có ba chức năng: lấy tín hiệu cảm biến, cảnh báo tại chỗ và giám sát/điều khiển từ xa. Trong bài trình bày, em đi từ bài toán đến phần cứng, sơ đồ kết nối chức năng, kiến trúc IoT, thuật toán và các chân ảo Blynk. Đại lượng hiển thị được gọi là chỉ số MQ-3, được tính từ ADC. Nội dung sơ đồ được thống nhất với bản PDF kết nối mới nhất của hệ thống.")
for sh in s.shapes:
    if sh['kind']=='text' and sh.get('y')==180:sh['h']=208
    if sh['kind']=='text' and sh.get('y')==718:sh['lines']=['Thời lượng thuyết trình: 10 phút']
slides.append(s)

s=retained(1,'01  •  Bài toán & mục tiêu',60,
"Thiết bị thu nhận phản ứng của MQ-3, hiển thị thông tin trên LCD và bật LED đỏ khi vượt ngưỡng. Blynk mở rộng giao diện ra web và điện thoại: người dùng có thể bật/tắt phép đo, thay đổi ngưỡng và theo dõi dữ liệu. Khi tắt đo, kết nối vẫn hoạt động để nhận lệnh bật lại. Hệ thống kết hợp phản hồi cục bộ và trao đổi dữ liệu qua Internet. Vì vậy, phần quan trọng không chỉ là đọc cảm biến mà còn là tổ chức đường truyền dữ liệu và đường điều khiển ngược về ESP32.")
slides.append(s)

s=make('Phần cứng và bảng kết nối','02  •  Thiết kế thiết bị',90,
"Sơ đồ phần cứng gồm ESP32 DevKit 30 chân, module MQ-3, LCD 1602 I2C và LED đỏ. Ngõ A0 của MQ-3 là đường lấy mẫu analog tại GPIO36, nhãn VP. D0 được nối với GPIO27, nhãn D27. Thuật toán lấy mẫu hiện tại sử dụng A0; D0 là đường kết nối ngõ ra số. LCD dùng SDA tại GPIO21 và SCL tại GPIO22, địa chỉ I2C 0x27. VCC của MQ-3 và VCC của LCD cùng nối vào VIN, tức hai tải mắc song song trên cùng đường nguồn. LED cảnh báo được điều khiển bởi GPIO26. Các khối dùng GND chung. USB đảm nhiệm cấp nguồn, nạp firmware và giao tiếp Serial qua CP210x. Chip đã nhận diện là ESP32-D0WD-V3 revision 3.1, flash 4 MB.",
"Thông tin kết nối được thống nhất với sơ đồ hệ thống trong PDF mới nhất.")
s.rect(90,275,950,505,CARD,EDGE)
rows=[('Thành phần / tín hiệu','Chân kết nối'),('MQ-3 • A0','GPIO36 / VP'),('MQ-3 • D0','GPIO27 / D27'),('LCD • SDA / SCL','GPIO21 / GPIO22'),('LCD • giao tiếp','I2C • 0x27 • 16 × 2'),('MQ-3 VCC + LCD VCC','VIN ESP32'),('LED đỏ cảnh báo','GPIO26 / D26'),('Các khối','GND chung'),('Nguồn / lập trình','USB • CP210x • COM5')]
for i,(a,b) in enumerate(rows):
    y=296+i*53
    s.text(115,y,480,a,26,TEAL if i==0 else WHITE,i==0)
    s.text(620,y,390,b,26,TEAL if i==0 else MUTED,i==0)
    if i<len(rows)-1:s.line(115,y+42,1015,y+42,EDGE,1)
s.rect(1080,275,430,220,'143A3D',radius=16)
s.text(1110,307,370,'BỘ XỬ LÝ',22,TEAL,True)
s.text(1110,366,370,'ESP32-D0WD-V3',31,WHITE,True)
s.text(1110,425,370,'Rev 3.1 • Flash 4 MB',25,MUTED)
s.rect(1080,530,430,250,CARD,EDGE)
s.text(1110,560,370,'ĐƯỜNG NGUỒN CHUNG',23,GOLD,True)
s.text(1110,620,370,'VIN → VCC MQ-3\nVIN → VCC LCD',29,WHITE)
s.text(1110,725,370,'Hai tải mắc song song.',23,MUTED)
slides.append(s)

s=make('Sơ đồ kết nối chức năng','03  •  Sơ đồ hệ thống',120,
"Sơ đồ này được trình bày lại từ trang đầu của PDF theo đúng định dạng bộ slide. Em bắt đầu từ đường nguồn màu vàng ở phía trên: VIN cấp chung cho module MQ-3 và cụm LCD. Tiếp theo là tín hiệu A0 đi vào GPIO36/VP để lấy mẫu; đường D0 của module được nối GPIO27/D27. Ở phía phải, GPIO21 và GPIO22 tạo bus I2C tới LCD. LED đỏ được điều khiển bởi GPIO26. GND là tham chiếu chung của các khối. USB cấp nguồn và cho phép lập trình ESP32. Đường dữ liệu từ thiết bị lên Internet được xử lý qua Wi-Fi và Blynk, nằm ở tầng kiến trúc IoT tiếp theo. Khi trình bày, em lần lượt chỉ đường nguồn, đường cảm biến, đường LCD và đường cảnh báo để giảng viên dễ theo dõi.",
"Nguồn VIN • Tín hiệu MQ-3 • LCD I2C • LED cảnh báo")
# Redrawn as native PowerPoint shapes, not a white PDF screenshot.
s.line(245,280,1340,280,GOLD,3)
s.line(245,280,245,345,GOLD,3);s.line(785,280,785,325,GOLD,3);s.line(1340,280,1340,345,GOLD,3)
for x in [245,785,1340]:s.rect(x-4,276,8,8,GOLD,radius=4)
s.text(535,239,520,'VIN: cấp nguồn chung MQ-3 và LCD',24,GOLD,True,'center')
s.rect(90,345,320,215,CARD,EDGE)
s.text(115,365,270,'MODULE MQ-3',30,WHITE,True)
s.text(115,425,270,'A0 • analog',25,TEAL)
s.text(115,491,270,'D0 • digital',25,MUTED)
s.rect(600,325,370,320,'172F42',TEAL)
s.text(625,345,320,'ESP32 DEVKIT',32,WHITE,True,'center')
s.text(625,412,320,'GPIO36 / VP',27,TEAL,True)
s.text(625,478,320,'GPIO27 / D27',27,MUTED,True)
s.text(625,580,320,'GND chung',25,MUTED,align='center')
s.line(410,442,600,442,TEAL,3,True)
s.line(410,508,600,508,MUTED,3,True)
s.rect(1190,345,320,215,CARD,EDGE)
s.text(1215,365,270,'LCD 1602 I2C',29,WHITE,True)
s.text(1215,425,270,'SDA • GPIO21',25,TEAL)
s.text(1215,491,270,'SCL • GPIO22',25,TEAL)
s.line(970,442,1190,442,TEAL,3,True)
s.line(970,508,1190,508,TEAL,3,True)
s.text(1010,380,140,'0x27',24,MUTED,True,'center')
s.line(245,560,245,603,MUTED,2);s.line(245,603,600,603,MUTED,2)
s.line(1340,560,1340,603,MUTED,2);s.line(970,603,1340,603,MUTED,2)
s.rect(90,675,320,105,CARD,EDGE)
s.text(115,690,270,'USB / CP210x',27,WHITE,True)
s.text(115,738,270,'Nguồn và lập trình',22,MUTED)
s.line(410,741,785,741,TEAL,3);s.line(785,741,785,645,TEAL,3,True)
s.rect(1190,675,320,105,'382735','7E4550')
s.text(1215,690,270,'LED ĐỎ',28,WHITE,True)
s.text(1215,738,270,'GPIO26 • cảnh báo',23,'FF9292')
s.line(970,625,1095,625,TEAL,3);s.line(1095,625,1095,730,TEAL,3);s.line(1095,730,1190,730,TEAL,3,True)
s.text(965,766,200,'GPIO26',22,TEAL,True,'center')
slides.append(s)

s=retained(3,'04  •  Kiến trúc kết nối IoT',75,
"Dữ liệu đi từ MQ-3 đến ESP32, qua Wi-Fi 2,4 GHz lên Blynk Cloud, rồi được hiển thị trên web hoặc ứng dụng điện thoại. Chiều ngược lại là lệnh V0 bật/tắt đo và V2 điều chỉnh ngưỡng được truyền từ giao diện về thiết bị. LCD và LED phản hồi tại chỗ. Blynk tổ chức dữ liệu và sự kiện theo thiết bị MayDoCon. ESP32 và điện thoại không bắt buộc cùng mạng, miễn có Internet. Khi dùng dữ liệu Viettel 4G/5G để demo, điện thoại phát điểm truy cập Wi-Fi 2,4 GHz cho ESP32.")
slides.append(s)

s=make('Firmware: đọc, xử lý và cảnh báo','05  •  Nguyên lý hoạt động',90,
"Luồng chương trình được tổng hợp từ trang nguyên lý hoạt động của PDF. Khi khởi động, ESP32 khởi tạo GPIO, LCD và NVS, sau đó kết nối Wi-Fi và Blynk. Khi phép đo được bật, timer lấy trung bình 16 mẫu ADC ở GPIO36 mỗi 500 mili giây danh định. Chỉ số I được tính bằng cách trừ mốc 1500, nhân hệ số 16/100, lấy phần nguyên và chặn về 0. Thuật toán so sánh I với ngưỡng T. Khi I lớn hơn T, GPIO26 bật LED; khi I giảm đến tối đa giữa T trừ 5 và 0, cảnh báo được xóa. Hysteresis giúp tránh bật/tắt liên tục gần ngưỡng. LCD và các giá trị cloud được cập nhật; trạng thái, ngưỡng và hàng đợi được lưu vào NVS.",
"Lấy mẫu → Tính chỉ số MQ-3 → So ngưỡng → Hiển thị và cập nhật Blynk")
steps=[('1','KHỞI TẠO','GPIO, LCD, NVS, Wi-Fi và Blynk.'),('2','LẤY MẪU','Trung bình 16 mẫu; chu kỳ 500 ms.'),('3','CẬP NHẬT','LCD, LED và các giá trị cloud.')]
for i,(n,title,body) in enumerate(steps):
    y=280+i*153
    s.rect(90,y,720,130,CARD,EDGE)
    s.text(115,y+30,65,n,42,TEAL,True)
    s.text(195,y+19,580,title,26,WHITE,True)
    s.text(195,y+66,580,body,25,MUTED)
s.rect(850,280,660,210,'23304A',radius=16)
s.text(880,309,600,'CHỈ SỐ MQ-3',25,GOLD,True)
s.text(880,366,600,'I = max(0, floor((ADC − 1500) × 16 / 100))',28,WHITE,True)
s.rect(850,525,660,215,CARD,EDGE)
s.text(880,555,600,'QUY TẮC CẢNH BÁO',25,TEAL,True)
s.text(880,611,600,'Bật: I > T\nXóa: I ≤ max(T − 5, 0)',29,WHITE)
s.text(95,772,1410,'Tắt V0 dừng phép đo và tắt LED; kết nối Blynk vẫn duy trì để nhận lệnh bật lại.',25,GOLD)
slides.append(s)

s=retained(5,'06  •  Điều khiển và cảnh báo Blynk',75,
"V0 là lệnh bật/tắt phép đo. V1 mang chỉ số MQ-3. V2 nhận ngưỡng do người dùng điều chỉnh. V3 biểu diễn cảnh báo với mức 0 hoặc 255, V4 báo trạng thái đo và V5 mang ADC trung bình. Khi Blynk kết nối, thiết bị đồng bộ V0 và V2. Mỗi đợt vượt ngưỡng tạo sự kiện canh_bao_nong_do_con. Firmware thử gửi cách nhau tối thiểu 60 giây; hàng đợi NVS có tối đa 16 mục để giữ các sự kiện trong quá trình gián đoạn kết nối. Timeline là nơi theo dõi sự kiện trên Blynk. Cơ chế cảnh báo tại chỗ và giao diện cloud cùng sử dụng kết quả xử lý ngưỡng của ESP32.")
for sh in s.shapes:
    if sh['kind']=='text' and sh.get('y')==687:
        sh['lines']=['Event: canh_bao_nong_do_con'];sh['size']=26;sh['h']=45
slides.append(s)

s=make('Tổng kết và hướng phát triển','07  •  Tổng kết dự án',45,
"Dự án kết hợp được cảm biến MQ-3, ESP32, LCD, LED và Blynk thành một chuỗi IoT. Phần cứng thực hiện lấy mẫu và cảnh báo cục bộ; Blynk cung cấp giao diện giám sát và điều khiển từ xa. Các kết nối chính trong sơ đồ gồm A0 tại GPIO36, D0 tại GPIO27, LCD I2C tại GPIO21/22, LED tại GPIO26 và nguồn VIN chung cho MQ-3/LCD. Hướng mở rộng gồm cấu hình Wi-Fi linh hoạt, bổ sung các thiết bị đo và phát triển giao diện giám sát. Em xin cảm ơn giảng viên và sẵn sàng trao đổi về phần cứng, chương trình và quá trình truyền dữ liệu.",
"Một chuỗi IoT: cảm biến → xử lý → hiển thị → cloud → điều khiển.")
for x,title,items,color in [(90,'CÁC CHỨC NĂNG CHÍNH',['Đọc MQ-3, hiển thị LCD, cảnh báo LED.','Điều khiển phép đo và ngưỡng qua Blynk.','Lưu trạng thái và hàng đợi sự kiện.'],TEAL),(825,'HƯỚNG MỞ RỘNG',['Cấu hình Wi-Fi linh hoạt khi đổi mạng.','Mở rộng nhiều thiết bị và điểm đo.','Phát triển giao diện giám sát.'],GOLD)]:
    s.rect(x,285,685,395,CARD,EDGE)
    s.text(x+30,317,625,title,28,color,True)
    y=395
    for item in items:y+=s.bullet(x+30,y,625,item,28)
s.text(95,738,1410,'ESP32  •  MQ-3  •  LCD 1602  •  LED  •  BLYNK',34,TEAL,True)
slides.append(s)

assert len(slides)==8 and sum(s.seconds for s in slides)==600
for i,s in enumerate(slides,1):
    s.line(90,830,1510,830)
    s.text(90,850,1100,'ESP32  /  MQ-3  /  BLYNK     •     DỰ ÁN HỌC PHẦN IoT',15,MUTED)
    s.text(1330,847,180,f'{i:02d} / {len(slides):02d}',18,MUTED,align='right')
    for sh in s.shapes:
        if sh['kind']!='line':
            assert sh['x']>=0 and sh['y']>=0 and sh['x']+sh['w']<=1601 and sh['y']+sh['h']<=900,(i,sh)

model=[{'title':s.title,'section':s.section,'seconds':s.seconds,'notes':s.notes,'shapes':s.shapes} for s in slides]
encoded=json.dumps(model,ensure_ascii=False,indent=2)
for forbidden in ['Bằng chứng hoạt động','Kịch bản trình diễn','ADC1_CH0','ADC1','Chân module theo ảnh','90 giây demo','chưa xác định','U?']:
    assert forbidden.casefold() not in encoded.casefold(),forbidden
(OUT/'deck-model.json').write_text(encoded,encoding='utf-8')
notes=['LỜI THUYẾT TRÌNH 10 PHÚT','8 slide • Thời lượng dự kiến: 10 phút.','']
elapsed=0
for i,s in enumerate(slides,1):
    end=elapsed+s.seconds
    notes.extend([f'SLIDE {i}: {s.title}',f'{elapsed//60:02d}:{elapsed%60:02d} – {end//60:02d}:{end%60:02d}',s.notes,''])
    elapsed=end
(OUT/'Ghi_chu_thuyet_trinh_10_phut.txt').write_text('\n'.join(notes),encoding='utf-8')
pdf=OUT.parent/'hardware/So_do_mach_IoT_moi_nhat.pdf'
(OUT/'source-integration.json').write_text(json.dumps({'source_pdf':str(pdf),'source_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'source_pages_used':[1,2,3],'placement':{'page1':'Slide 4 - native functional schematic','page2':'Slide 3 - hardware connection table','page3':'Slide 6 - firmware operating sequence'},'removed_sections':['06 - Bằng chứng hoạt động','07 - Kịch bản trình diễn'],'slides':8,'planned_seconds':600},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'slides':8,'seconds':600,'diagram_slide':4,'source_pdf':pdf.name,'native_shapes':sum(len(s.shapes) for s in slides)},ensure_ascii=False))
