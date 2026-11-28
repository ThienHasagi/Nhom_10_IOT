"""Create an editable PPTX, speaker notes and previews using only Python stdlib."""
if __name__ == '__main__':
    # Current deck is exported by PowerPoint; legacy drawing helpers remain below.
    from pathlib import Path
    import runpy
    import shutil
    import subprocess
    import sys
    task_root = Path(__file__).resolve().parent
    runpy.run_path(str(task_root / 'revise_deck.py'), run_name='__main__')
    shell = shutil.which('pwsh') or shutil.which('powershell')
    if not shell:
        raise SystemExit('PowerShell is required for native PowerPoint export.')
    subprocess.run([shell, '-NoProfile', '-File', str(task_root / 'export_powerpoint.ps1')],
                   check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    raise SystemExit(0)

from pathlib import Path
from xml.sax.saxutils import escape
import ctypes
from ctypes import wintypes
import hashlib
import html
import json
import math
import zipfile

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)
W, H, SCALE = 1600, 900, 7620
NAVY, CARD, EDGE = "101B2E", "17263D", "2B3F59"
WHITE, MUTED, TEAL, GOLD, RED = "F4F7FC", "AABBD0", "45DBC3", "FFCB76", "FF9292"

# Measure real Arial glyphs, including Vietnamese, without installing a package.
gdi = ctypes.WinDLL("gdi32")
gdi.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
gdi.CreateCompatibleDC.restype = ctypes.c_void_p
gdi.CreateFontW.argtypes = [ctypes.c_int] * 5 + [wintypes.DWORD] * 8 + [wintypes.LPCWSTR]
gdi.CreateFontW.restype = ctypes.c_void_p
gdi.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
gdi.SelectObject.restype = ctypes.c_void_p
gdi.GetTextExtentPoint32W.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.SIZE)]
FONT_CACHE = {}

def measure(s, px, bold=False):
    key = (px, bold)
    if key not in FONT_CACHE:
        dc = gdi.CreateCompatibleDC(None)
        font = gdi.CreateFontW(-int(px), 0, 0, 0, 700 if bold else 400, 0, 0, 0, 1, 0, 0, 5, 0, "Arial")
        gdi.SelectObject(dc, font)
        FONT_CACHE[key] = (dc, font)
    size = wintypes.SIZE()
    if not gdi.GetTextExtentPoint32W(FONT_CACHE[key][0], s, len(s), ctypes.byref(size)):
        raise RuntimeError("Font measurement failed")
    return size.cx

def wrap(s, width, px, bold=False):
    lines = []
    for paragraph in s.split("\n"):
        line = ""
        for word in paragraph.split():
            candidate = (line + " " + word).strip()
            if line and measure(candidate, px, bold) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines

class Slide:
    def __init__(self, title, section, seconds, notes):
        self.title, self.section, self.seconds, self.notes = title, section, seconds, notes
        self.shapes = []
    def rect(self, x, y, w, h, fill=CARD, line=None, radius=16):
        self.shapes.append(dict(kind="rect", x=x, y=y, w=w, h=h, fill=fill, line=line, radius=radius))
    def text(self, x, y, w, content, size=28, color=WHITE, bold=False, align="left"):
        lines = wrap(content, w-4, size, bold)
        height = math.ceil(len(lines)*size*1.2 + 10)
        for line in lines:
            assert measure(line, size, bold) <= w, (self.title, line, w)
        self.shapes.append(dict(kind="text", x=x, y=y, w=w, h=height, lines=lines, size=size, color=color, bold=bold, align=align))
        return height
    def line(self, x, y, x2, y2, color=EDGE, width=3, arrow=False):
        self.shapes.append(dict(kind="line", x=x, y=y, x2=x2, y2=y2, color=color, width=width, arrow=arrow))
    def bullet(self, x, y, w, content, size=28, color=WHITE):
        self.rect(x, y+10, 7, 7, TEAL, radius=3)
        return self.text(x+23, y, w-23, content, size, color)+10
    def header(self, subtitle):
        self.text(90, 54, 1400, self.section.upper(), 20, TEAL, True)
        self.text(90, 105, 1420, self.title, 49, WHITE, True)
        self.text(90, 180, 1400, subtitle, 26, MUTED)
    def footer(self, index):
        self.line(90, 830, 1510, 830)
        self.text(90, 850, 1100, "ESP32  /  MQ-3  /  BLYNK     •     DỰ ÁN HỌC PHẦN IoT", 15, MUTED)
        self.text(1330, 847, 180, f"{index:02d} / 09", 18, MUTED, align="right")

slides = []

def slide(title, section, seconds, notes):
    s = Slide(title, section, seconds, notes)
    slides.append(s)
    return s

s = slide("Hệ thống IoT phát hiện hơi cồn", "Giới thiệu", 45,
"Em xin trình bày dự án hệ thống IoT phát hiện hơi cồn sử dụng ESP32, cảm biến MQ-3 và nền tảng Blynk. Thiết bị đọc phản ứng cảm biến, hiển thị tại chỗ trên LCD và bật LED khi vượt ngưỡng; đồng thời cho phép giám sát, bật/tắt phép đo qua Internet. Phiên bản hiện tại đã được nạp lên thiết bị và xác nhận Online trên Blynk Cloud. Trong 10 phút, em trình bày mục tiêu, phần cứng, luồng xử lý, kết quả và một phần demo ngắn. Phạm vi dự án là phát hiện phản ứng với hơi cồn; hệ thống chưa được hiệu chuẩn để kết luận nồng độ cồn trong máu.")
s.text(95, 76, 1100, "BÁO CÁO DỰ ÁN  •  HỌC PHẦN IoT", 23, TEAL, True)
s.text(95, 180, 1100, "HỆ THỐNG IoT\nPHÁT HIỆN HƠI CỒN", 74, WHITE, True)
s.text(98, 393, 1040, "Đo tại chỗ • Cảnh báo vượt ngưỡng\nGiám sát và điều khiển từ xa bằng Blynk", 32, MUTED)
s.rect(100, 537, 520, 65, "143A3D", radius=10)
s.text(125, 553, 470, "ĐÃ XÁC NHẬN KẾT NỐI BLYNK", 24, TEAL, True)
s.text(100, 658, 1060, "ESP32   +   MQ-3   +   LCD 1602 I2C   +   LED", 29, WHITE)
s.text(100, 718, 1060, "Thời lượng: 10 phút, gồm 90 giây demo", 24, MUTED)
# A native vector illustration: board + simple signal bars.
s.rect(1250, 200, 240, 365, CARD, EDGE, 25)
s.rect(1280, 255, 180, 160, "233C54", TEAL, 10)
s.text(1301, 306, 140, "ESP32", 32, WHITE, True, "center")
for y in range(250, 510, 32):
    s.rect(1235, y, 15, 9, GOLD, radius=0)
    s.rect(1490, y, 15, 9, GOLD, radius=0)
for i, height in enumerate([30, 55, 90, 130]):
    s.rect(1275+i*45, 725-height, 25, height, TEAL, radius=4)
s.text(1230, 748, 300, "THIẾT BỊ → CLOUD", 18, MUTED, align="center")

s = slide("Từ cảnh báo tại chỗ đến giám sát từ xa", "01  •  Bài toán & mục tiêu", 60,
"Ở bản demo ban đầu, cảm biến đã làm LCD hiển thị và LED đỏ sáng khi có hơi cồn. Tuy nhiên, người sử dụng phải đứng cạnh thiết bị để quan sát. Mục tiêu phát triển là đưa thông tin lên Blynk để theo dõi từ điện thoại hoặc web, điều chỉnh ngưỡng và bật/tắt phép đo. Khi vượt ngưỡng, thiết bị cảnh báo tại chỗ và tạo sự kiện để xem lại trên Timeline. Bật/tắt ở đây là bật/tắt chức năng đo: ESP32 và kết nối mạng vẫn hoạt động để nhận lệnh bật lại. Điểm quan trọng của dự án IoT là nối được vòng dữ liệu từ cảm biến tới cloud và vòng điều khiển từ người dùng trở lại thiết bị.")
s.header("Một thiết bị, hai lớp tương tác: tại chỗ và qua Internet.")
for x, n, title, body in [
    (90,"01","Thu thập tín hiệu","Đọc MQ-3 và cập nhật chỉ số phản ứng với hơi cồn."),
    (575,"02","Cảnh báo tại chỗ","LCD 1602 và LED đỏ phản hồi khi vượt ngưỡng."),
    (1060,"03","Điều khiển từ xa","Blynk web/app: bật/tắt đo, chỉnh ngưỡng, xem sự kiện.")]:
    s.rect(x, 300, 450, 350, CARD, EDGE)
    s.text(x+28, 327, 390, n, 46, TEAL, True)
    s.text(x+28, 412, 394, title, 32, WHITE, True)
    s.text(x+28, 480, 390, body, 29, MUTED)
s.rect(90, 700, 1420, 83, "23304A", radius=10)
s.text(115, 721, 1370, "Phạm vi: mô hình phát hiện hơi cồn và minh họa chuỗi kết nối IoT.", 28, GOLD, True)

s = slide("Phần cứng và kết nối", "02  •  Thiết kế thiết bị", 75,
"Bộ xử lý là ESP32; lần kiểm tra bằng esptool xác nhận chip ESP32-D0WD-V3, revision 3.1, flash 4 MB. MQ-3 cung cấp tín hiệu analog vào GPIO36 thuộc ADC1. LED cảnh báo dùng GPIO26. LCD 1602 dùng giao tiếp I2C, SDA là GPIO21, SCL là GPIO22 và địa chỉ được cấu hình 0x27. Thiết bị được cấp nguồn qua USB khi demo. Những chân và địa chỉ này là cấu hình của firmware và mô tả bàn giao; phần đi dây thực tế chưa được đo lại toàn bộ. Về điện, cần kiểm tra điện áp analog của module MQ-3 và mức kéo lên I2C, vì module cấp 5 V không mặc nhiên tạo tín hiệu phù hợp đầu vào ESP32. Không kết nối AO 5 V trực tiếp vào ADC.")
s.header("Sơ đồ chân theo firmware và cấu hình bàn giao.")
s.rect(90, 280, 900, 490, CARD, EDGE)
rows = [
    ("Thành phần", "Kết nối / vai trò"),
    ("MQ-3 • ngõ ra analog", "GPIO36 / ADC1"),
    ("LED đỏ cảnh báo", "GPIO26"),
    ("LCD 1602 I2C", "SDA21 • SCL22 • 0x27"),
    ("Nguồn & lập trình", "USB / UART COM5")]
for i, (a,b) in enumerate(rows):
    y = 310+i*88
    s.text(120, y, 420, a, 28, TEAL if i==0 else WHITE, i==0)
    s.text(550, y, 410, b, 28, TEAL if i==0 else MUTED, i==0)
    if i<4: s.line(120,y+62,960,y+62,EDGE,1)
s.rect(1030, 280, 480, 250, "143A3D", radius=16)
s.text(1060, 308, 420, "ĐÃ ĐỌC TỪ CHIP", 21, TEAL, True)
s.text(1060, 365, 420, "ESP32-D0WD-V3", 34, WHITE, True)
s.text(1060, 430, 420, "Rev 3.1  •  Flash 4 MB", 28, MUTED)
s.text(1045, 580, 445, "Cần kiểm tra mức áp AO và pull-up I2C trước khi kết luận an toàn điện.", 29, GOLD, True)

s = slide("Kiến trúc kết nối IoT", "03  •  Thiết bị ↔ Cloud ↔ Người dùng", 75,
"Dữ liệu đi theo chiều từ MQ-3 tới ADC của ESP32, được xử lý rồi gửi lên Blynk Cloud. Từ đó web và ứng dụng điện thoại hiển thị giá trị. Theo chiều ngược lại, công tắc V0 và thanh ngưỡng V2 gửi lệnh qua cloud về ESP32. LCD và LED được điều khiển cục bộ; sự kiện cảnh báo được đưa lên Timeline và đã cấu hình push cho chủ thiết bị. ESP32 kết nối Wi-Fi 2,4 GHz; laptop và điện thoại không cần cùng mạng với ESP32, chỉ cần có Internet để truy cập Blynk. Nếu dùng Viettel 4G hoặc 5G, điện thoại phát hotspot Wi-Fi 2,4 GHz cho ESP32. 5G di động và Wi-Fi 5 GHz là hai khái niệm khác nhau.")
s.header("Dữ liệu đi lên cloud; lệnh điều khiển quay về ESP32.")
nodes=[(90,300,230,"MQ-3","Tín hiệu analog"),(395,300,285,"ESP32","Xử lý + Wi-Fi"),(805,300,285,"Blynk Cloud","Dữ liệu + sự kiện"),(1215,300,295,"Web / App","Giám sát, điều khiển")]
for x,y,w,title,body in nodes:
    s.rect(x,y,w,185,CARD,TEAL if title=="ESP32" else EDGE)
    s.text(x+15,y+34,w-30,title,33,WHITE,True,"center")
    s.text(x+15,y+105,w-30,body,23,MUTED,align="center")
for a,b in [(320,395),(680,805),(1090,1215)]: s.line(a+10,392,b-12,392,TEAL,4,True)
s.text(670, 253, 180, "Wi-Fi 2,4 GHz", 21, TEAL, True, "center")
s.line(537,485,537,624,EDGE,3,True)
s.rect(395,625,285,125,CARD,EDGE)
s.text(415,652,245,"LCD + LED",31,WHITE,True,"center")
s.text(415,701,245,"Phản hồi tại chỗ",21,MUTED,align="center")
s.line(947,485,947,624,EDGE,3,True)
s.rect(805,625,285,125,CARD,EDGE)
s.text(825,652,245,"Timeline / Push",28,WHITE,True,"center")
s.text(825,701,245,"Lịch sử trên cloud",21,MUTED,align="center")
s.line(1358,500,1358,555,TEAL,3)
s.line(1358,555,570,555,TEAL,3,True)
s.text(705,568,650,"Lệnh về thiết bị: V0 bật/tắt • V2 ngưỡng",23,TEAL,True,"center")

s = slide("Firmware: đọc, xử lý và quyết định cảnh báo", "04  •  Luồng xử lý", 75,
"Trong setup, firmware khởi tạo GPIO, LCD, NVS và kết nối mạng. Trong loop, timer xử lý việc đo còn Blynk xử lý truyền dữ liệu và nhận lệnh. Khi bật đo, mỗi 500 mili giây lấy trung bình 16 mẫu ADC. Công thức kế thừa là lấy ADC trừ 1500 rồi nhân 0,16, chặn giá trị âm về 0 và lấy phần nguyên. Em gọi kết quả này là chỉ số MQ-3 vì chưa có dữ liệu hiệu chuẩn để chuyển sang nồng độ máu. Cảnh báo bật khi chỉ số lớn hơn ngưỡng. Hysteresis 5 đơn vị giữ cảnh báo cho đến khi chỉ số giảm đủ thấp, giúp giảm nhấp nháy. Ví dụ ngưỡng 50 thì chỉ số 51 bật cảnh báo, còn 45 trở xuống sẽ xóa cảnh báo. Ngưỡng thực tế có thể thay đổi từ Blynk.")
s.header("Chu kỳ danh định 500 ms; khi tắt đo, kết nối Blynk vẫn được duy trì.")
steps=[("1","LẤY MẪU","Trung bình 16 mẫu ADC từ GPIO36."),("2","TÍNH CHỈ SỐ","Chặn về 0, sau đó lấy phần nguyên."),("3","CẬP NHẬT","LCD, LED và dữ liệu gửi lên Blynk.")]
for i,(n,t,b) in enumerate(steps):
    y=285+i*145
    s.rect(90,y,730,122,CARD,EDGE)
    s.text(118,y+27,60,n,39,TEAL,True)
    s.text(195,y+19,590,t,25,WHITE,True)
    s.text(195,y+63,590,b,25,MUTED)
s.rect(860,285,650,210,"23304A",radius=16)
s.text(890,315,590,"Chỉ số = max(0, (ADC − 1500) × 0,16)",30,GOLD,True)
s.text(890,412,590,"Chưa phải phép đo BAC đã hiệu chuẩn.",25,WHITE)
s.rect(860,525,650,190,CARD,EDGE)
s.text(890,550,590,"Ví dụ ngưỡng = 50",29,TEAL,True)
s.text(890,604,590,"Bật cảnh báo: chỉ số > 50\nXóa cảnh báo: chỉ số ≤ 45",28,WHITE)
s.text(95,753,1410,"Không dùng chỉ số này để kết luận tình trạng pháp lý hoặc nồng độ cồn trong máu.",25,GOLD)

s = slide("Điều khiển và cảnh báo trên Blynk", "05  •  Virtual Pins & Events", 60,
"Các chân ảo tạo giao diện giữa phần cứng và Blynk: V0 là công tắc bật/tắt phép đo, V1 là chỉ số MQ-3, V2 là ngưỡng, V3 là đèn cảnh báo, V4 báo trạng thái đo thực tế và V5 là ADC. Khi tắt V0, thiết bị dừng lấy mẫu và tắt LED nhưng vẫn giữ mạng để nhận lệnh bật lại. Event có mã canh_bao_nong_do_con đã được tạo, bật Timeline và chọn push tới chủ thiết bị. Mỗi đợt vượt ngưỡng tạo một cảnh báo; phần mềm thử gửi tối đa một event mỗi phút. Khi offline, hàng đợi NVS giữ tối đa 16 cảnh báo để thử gửi sau. Cần phân biệt đã gọi API với đã giao thông báo: logEvent không có xác nhận từng event. Push trên điện thoại chưa được thử thực tế.")
s.header("Công tắc điều khiển phép đo; ESP32 vẫn có nguồn để nhận lệnh từ xa.")
mapping=[("V0","Bật / tắt đo"),("V1","Chỉ số MQ-3"),("V2","Ngưỡng cảnh báo"),("V3","LED cảnh báo 0 / 255"),("V4","Trạng thái đo 0 / 1"),("V5","ADC trung bình 0–4095")]
for i,(pin,meaning) in enumerate(mapping):
    y=282+i*76
    s.rect(90,y,700,62,CARD,EDGE,8)
    s.text(115,y+12,85,pin,28,TEAL,True)
    s.text(220,y+12,545,meaning,28,WHITE)
s.rect(835,282,675,365,CARD,EDGE)
s.text(865,310,610,"SỰ KIỆN VƯỢT NGƯỠNG",29,WHITE,True)
y=382
for line in ["Một cảnh báo cho mỗi đợt vượt ngưỡng.","Thử gửi tối đa một lần / phút.","Offline: lưu tối đa 16 mục trong NVS.","Timeline lưu lịch sử trên Blynk Cloud."]:
    y += s.bullet(865,y,610,line,26)
s.text(855,687,635,"Đã cấu hình push; chưa xác minh nhận thông báo trên điện thoại.",27,GOLD,True)

s = slide("Kết quả đã kiểm chứng", "06  •  Bằng chứng hoạt động", 60,
"Sau khi xử lý driver USB và xác định đúng COM5, em đã đọc chip, sao lưu toàn bộ flash 4 MB trước khi nạp. Firmware mới được build thành công, esptool ghi và xác minh hash dữ liệu. Log sau khởi động cho thấy Wi-Fi connected, Blynk Ready với ping 95 mili giây, rồi callback Blynk connected. Quan trọng hơn, API cloud trả hardware_connected bằng true. Giá trị trên cloud có V1 bằng 0, V4 bằng 1 và V5 bằng 320 tại thời điểm kiểm tra. Trong khoảng quan sát Serial, ADC dao động từ 306 đến 334. Đây là bằng chứng cho đường truyền thiết bị tới cloud, không phải kết quả hiệu chuẩn cảm biến hay bằng chứng rằng mọi cảnh báo đã đến điện thoại. Các số trên slide là ảnh chụp trạng thái kiểm tra ngày 17/11/2026.")
s.header("Đối chiếu hai phía: log thiết bị và phản hồi từ Blynk Cloud.")
s.rect(90,285,1420,78,"143A3D",radius=10)
s.text(120,303,1360,"MayDoCon  •  hardware_connected = true  •  ONLINE",33,TEAL,True)
s.rect(90,399,810,300,CARD,EDGE)
s.text(120,428,750,"LOG SERIAL SAU KHI NẠP",23,MUTED,True)
s.text(120,493,750,"WiFi connected\nReady (ping: 95ms).\nBlynk connected; requesting V0/V2",27,WHITE)
for x,y,value,label in [(945,399,"320","ADC trên cloud"),(1240,399,"0","Chỉ số MQ-3"),(945,570,"1","Đang bật đo"),(1240,570,"4 MB","Flash đã sao lưu")]:
    s.rect(x,y,270,150,CARD,EDGE)
    s.text(x+15,y+18,240,value,48,TEAL,True,"center")
    s.text(x+15,y+94,240,label,23,MUTED,align="center")
s.text(95,756,1410,"Số liệu quan sát ngày 17/11/2026; không phải thông số độ chính xác hay kết quả đo nồng độ máu.",23,MUTED)

s = slide("Demo trực tiếp trong 90 giây", "07  •  Kịch bản trình diễn", 90,
"Trước khi bắt đầu thuyết trình, em cấp nguồn cho thiết bị và chờ cảm biến ổn định. Em chuẩn bị Internet bằng router 2,4 GHz hoặc hotspot điện thoại có dữ liệu Viettel 4G/5G và phát Wi-Fi 2,4 GHz. Với firmware hiện tại, SSID và mật khẩu được cấu hình cố định; thay mạng khác phải cập nhật firmware hoặc dùng hotspot có cùng thông tin đã lưu. Trong demo, 15 giây đầu em cho thấy MayDoCon Online. Tiếp theo, em tắt và bật V0 để minh họa điều khiển từ web. Sau đó em cho giảng viên quan sát ADC và chỉ số khi cảm biến phản ứng, cùng LED và LCD khi vượt ngưỡng đã chọn. Cuối cùng em mở Timeline để quan sát event nếu đã được cloud tiếp nhận. Nếu chưa nhận push hoặc event đang chờ, em trình bày đúng trạng thái thực tế, không khẳng định đã gửi thành công.")
s.header("Chuẩn bị nguồn USB, Internet và trạng thái Online trước khi bắt đầu.")
demo=[("15s","Kết nối","Mở MayDoCon, xác nhận Online."),("20s","Điều khiển","Tắt/bật V0; quan sát trạng thái đo."),("35s","Phản ứng cảm biến","Quan sát ADC, chỉ số, LCD và LED."),("20s","Lịch sử cảnh báo","Xem Timeline khi event được tiếp nhận.")]
for i,(time,title,body) in enumerate(demo):
    y=279+i*112
    s.rect(90,y,1420,94,CARD,EDGE,10)
    s.text(115,y+20,130,time,37,TEAL,True)
    s.text(275,y+13,380,title,29,WHITE,True)
    s.text(700,y+21,770,body,27,MUTED)
s.rect(90,750,1420,55,"23304A",radius=8)
s.text(110,761,1380,"5G di động cung cấp Internet  ≠  Wi-Fi 5 GHz. ESP32 cần Wi-Fi 2,4 GHz.",24,GOLD,True)

s = slide("Giới hạn và hướng phát triển", "08  •  Đánh giá dự án", 60,
"Kết quả chính của dự án là hoàn thành chuỗi đọc cảm biến, xử lý cục bộ, gửi dữ liệu và điều khiển qua Blynk. Tuy nhiên, công thức từ ADC sang chỉ số mới là ánh xạ kế thừa, chưa có hiệu chuẩn với mẫu chuẩn và chưa bù nhiệt độ, độ ẩm. Phần điện áp ADC, nguồn và thời gian ổn định cảm biến cần được đo và đánh giá thêm. Lịch sử Blynk có giới hạn dịch vụ, hàng đợi có dung lượng hữu hạn và không bảo đảm giao nhận từng event. Wi-Fi hiện cấu hình cố định nên chưa thuận tiện khi mang đi demo. Hướng phát triển ưu tiên là hiệu chuẩn, cải thiện độ ổn định, cấu hình Wi-Fi tại chỗ và kiểm thử thông báo đầu cuối trên điện thoại. Em xin kết thúc phần trình bày và sẵn sàng trao đổi với giảng viên.\n\nNguồn kỹ thuật:\nEspressif ESP32-WROOM-32: https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf\nEspressif ADC: https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html\nWinsen MQ-3B (cần đối chiếu đúng biến thể cảm biến): https://www.winsen-sensor.com/product/mq-3b.html\nBlynk Events: https://docs.blynk.io/en/blynk.console/templates/events\nBlynk API: https://docs.blynk.io/en/blynk.cloud/device-https-api/is-device-connected\nBằng chứng dự án: tools/new-firmware-serial.txt, tools/cloud-values.json, tools/upload.log.")
s.header("Đã hoàn thành kết nối IoT; độ chính xác đo lường cần được đánh giá riêng.")
for x,title,items,color in [
    (90,"ĐÃ THỰC HIỆN",["Đọc MQ-3, xử lý ngưỡng và cảnh báo cục bộ.","Blynk Online; dữ liệu ADC lên cloud.","Điều khiển đo, lưu trạng thái và hàng đợi."],TEAL),
    (825,"ƯU TIÊN HOÀN THIỆN",["Hiệu chuẩn, bù môi trường và kiểm tra điện áp.","Cấu hình Wi-Fi linh hoạt khi đổi mạng.","Kiểm thử push, mất mạng và giới hạn event."],GOLD)]:
    s.rect(x,285,685,398,CARD,EDGE)
    s.text(x+30,314,625,title,28,color,True)
    y=390
    for item in items: y+=s.bullet(x+30,y,625,item,28)
s.text(95,718,1410,"Chỉ số MQ-3 ≠ nồng độ cồn trong máu đã hiệu chuẩn.",33,GOLD,True)
s.text(95,785,1400,"Nguồn: Espressif • Winsen • Blynk. Liên kết và lời thuyết trình nằm trong ghi chú slide.",19,MUTED)

assert len(slides)==9 and sum(s.seconds for s in slides)==600
for i,s in enumerate(slides,1):
    s.footer(i)
    for sh in s.shapes:
        if sh['kind']!='line':
            assert sh['x']>=0 and sh['y']>=0 and sh['x']+sh['w']<=W+1 and sh['y']+sh['h']<=H, (i,sh)

NS='xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
XML='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
EMPTY_TREE='<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'

def emu(value): return str(round(value*SCALE))
def rels(items):
    return XML+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{kind}" Target="{target}"/>' for rid,kind,target in items)+'</Relationships>'

def xfrm(sh):
    return f'<a:xfrm><a:off x="{emu(sh["x"])}" y="{emu(sh["y"])}"/><a:ext cx="{emu(sh["w"])}" cy="{emu(sh["h"])}"/></a:xfrm>'

def shape_xml(sh, ident):
    if sh['kind']=='line':
        x,y,x2,y2=sh['x'],sh['y'],sh['x2'],sh['y2']
        flip=' flipH="1"' if x2<x else ''
        if y2<y: flip+=' flipV="1"'
        return f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{ident}" name="Connector {ident}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm{flip}><a:off x="{emu(min(x,x2))}" y="{emu(min(y,y2))}"/><a:ext cx="{emu(abs(x2-x))}" cy="{emu(abs(y2-y))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{emu(sh["width"])}"><a:solidFill><a:srgbClr val="{sh["color"]}"/></a:solidFill>{"<a:headEnd type=\"none\"/><a:tailEnd type=\"triangle\"/>" if sh["arrow"] else ""}</a:ln></p:spPr><p:style><a:lnRef idx="0"><a:schemeClr val="accent1"/></a:lnRef><a:fillRef idx="0"><a:schemeClr val="accent1"/></a:fillRef><a:effectRef idx="0"><a:schemeClr val="accent1"/></a:effectRef><a:fontRef idx="minor"><a:schemeClr val="lt1"/></a:fontRef></p:style></p:cxnSp>'
    base=f'<p:sp><p:nvSpPr><p:cNvPr id="{ident}" name="{sh["kind"]} {ident}"/><p:cNvSpPr{" txBox=\"1\"" if sh["kind"]=="text" else ""}/><p:nvPr/></p:nvSpPr><p:spPr>'+xfrm(sh)
    if sh['kind']=='rect':
        geometry='roundRect' if sh['radius'] else 'rect'
        border=f'<a:ln w="{emu(1)}"><a:solidFill><a:srgbClr val="{sh["line"]}"/></a:solidFill></a:ln>' if sh['line'] else '<a:ln><a:noFill/></a:ln>'
        return base+f'<a:prstGeom prst="{geometry}"><a:avLst><a:gd name="adj" fmla="val 8000"/></a:avLst></a:prstGeom><a:solidFill><a:srgbClr val="{sh["fill"]}"/></a:solidFill>'+border+'</p:spPr></p:sp>'
    fontsz=round(sh['size']*75)
    algn={'left':'l','center':'ctr','right':'r'}[sh['align']]
    paras=''
    for line in sh['lines']:
        paras+=f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="120000"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft></a:pPr><a:r><a:rPr lang="vi-VN" sz="{fontsz}" b="{1 if sh["bold"] else 0}" dirty="0"><a:solidFill><a:srgbClr val="{sh["color"]}"/></a:solidFill><a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr><a:t>{escape(line)}</a:t></a:r><a:endParaRPr lang="vi-VN" sz="{fontsz}"/></a:p>'
    return base+'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"/><a:lstStyle/>'+paras+'</p:txBody></p:sp>'

def slide_xml(s):
    return XML+f'<p:sld {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{NAVY}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>'+EMPTY_TREE+''.join(shape_xml(sh,i+2) for i,sh in enumerate(s.shapes))+'</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'

def notes_xml(s, index):
    paras=''.join('<a:p><a:r><a:rPr lang="vi-VN" sz="1200"/><a:t>'+escape(line)+'</a:t></a:r></a:p>' for line in (f'SLIDE {index} • {s.seconds} GIÂY\n'+s.notes).split('\n'))
    return XML+f'<p:notes {NS}><p:cSld><p:spTree>'+EMPTY_TREE+'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Speaker Notes"/><p:cNvSpPr/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>'+paras+'</p:txBody></p:sp></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'

theme=XML+'''<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="IoT Navy"><a:themeElements><a:clrScheme name="IoT"><a:dk1><a:srgbClr val="101B2E"/></a:dk1><a:lt1><a:srgbClr val="F4F7FC"/></a:lt1><a:dk2><a:srgbClr val="17263D"/></a:dk2><a:lt2><a:srgbClr val="AABBD0"/></a:lt2><a:accent1><a:srgbClr val="45DBC3"/></a:accent1><a:accent2><a:srgbClr val="FFCB76"/></a:accent2><a:accent3><a:srgbClr val="FF9292"/></a:accent3><a:accent4><a:srgbClr val="6688AA"/></a:accent4><a:accent5><a:srgbClr val="B19CFF"/></a:accent5><a:accent6><a:srgbClr val="75BFFF"/></a:accent6><a:hlink><a:srgbClr val="45DBC3"/></a:hlink><a:folHlink><a:srgbClr val="B19CFF"/></a:folHlink></a:clrScheme><a:fontScheme name="Arial"><a:majorFont><a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:majorFont><a:minorFont><a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:minorFont></a:fontScheme><a:fmtScheme name="Basic"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="28575"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'''
clrmap='<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
NOTES_MASTER_BODY='<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes Body Placeholder"/><p:cNvSpPr/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="685800" y="4114800"/><a:ext cx="5486400" cy="3886200"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="vi-VN" sz="1200"/></a:p></p:txBody></p:sp>'
files={
 '_rels/.rels':XML+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>',
 'docProps/core.xml':XML+'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Hệ thống IoT phát hiện hơi cồn - ESP32, MQ-3, Blynk</dc:title><dc:subject>Báo cáo 10 phút</dc:subject><dc:creator>Dự án IoT</dc:creator><dc:description>9 slide, sơ đồ chỉnh sửa được và ghi chú thuyết trình tiếng Việt.</dc:description></cp:coreProperties>',
 'docProps/app.xml':XML+'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>IoT Presentation Builder</Application><PresentationFormat>Widescreen</PresentationFormat><Slides>9</Slides><Notes>9</Notes></Properties>',
 'ppt/theme/theme1.xml':theme,
 'ppt/slideMasters/slideMaster1.xml':XML+f'<p:sldMaster {NS}><p:cSld name="IoT Master"><p:spTree>'+EMPTY_TREE+'</p:spTree></p:cSld>'+clrmap+'<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>',
 'ppt/slideMasters/_rels/slideMaster1.xml.rels':rels([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','theme','../theme/theme1.xml')]),
 'ppt/slideLayouts/slideLayout1.xml':XML+f'<p:sldLayout {NS} type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>'+EMPTY_TREE+'</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>',
 'ppt/slideLayouts/_rels/slideLayout1.xml.rels':rels([('rId1','slideMaster','../slideMasters/slideMaster1.xml')]),
 'ppt/notesMasters/notesMaster1.xml':XML+f'<p:notesMaster {NS}><p:cSld><p:spTree>'+EMPTY_TREE+NOTES_MASTER_BODY+'</p:spTree></p:cSld>'+clrmap+'<p:notesStyle/></p:notesMaster>',
 'ppt/notesMasters/_rels/notesMaster1.xml.rels':rels([('rId1','theme','../theme/theme1.xml')]),
}
files['ppt/presentation.xml']=XML+f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>'+''.join(f'<p:sldId id="{256+i}" r:id="rId{i+2}"/>' for i in range(1,10))+'</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle/></p:presentation>'
files['ppt/_rels/presentation.xml.rels']=rels([('rId1','slideMaster','slideMasters/slideMaster1.xml'),('rId2','notesMaster','notesMasters/notesMaster1.xml')]+[(f'rId{i+2}','slide',f'slides/slide{i}.xml') for i in range(1,10)])
for i,s in enumerate(slides,1):
    files[f'ppt/slides/slide{i}.xml']=slide_xml(s)
    files[f'ppt/slides/_rels/slide{i}.xml.rels']=rels([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','notesSlide',f'../notesSlides/notesSlide{i}.xml')])
    files[f'ppt/notesSlides/notesSlide{i}.xml']=notes_xml(s,i)
    files[f'ppt/notesSlides/_rels/notesSlide{i}.xml.rels']=rels([('rId1','notesMaster','../notesMasters/notesMaster1.xml'),('rId2','slide',f'../slides/slide{i}.xml')])

content={'ppt/presentation.xml':'presentationml.presentation.main','ppt/slideMasters/slideMaster1.xml':'presentationml.slideMaster','ppt/slideLayouts/slideLayout1.xml':'presentationml.slideLayout','ppt/notesMasters/notesMaster1.xml':'presentationml.notesMaster'}
for i in range(1,10):
    content[f'ppt/slides/slide{i}.xml']='presentationml.slide'
    content[f'ppt/notesSlides/notesSlide{i}.xml']='presentationml.notesSlide'
files['[Content_Types].xml']=XML+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+''.join(f'<Override PartName="/{path}" ContentType="application/vnd.openxmlformats-officedocument.{kind}+xml"/>' for path,kind in content.items())+'<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>'

pptx=OUT/'Bao_cao_IoT_ESP32_MQ3_Blynk_10_phut.pptx'
with zipfile.ZipFile(pptx,'w',zipfile.ZIP_DEFLATED) as z:
    for name,value in files.items(): z.writestr(name,value.encode('utf-8'))

def svg(s):
    shapes=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(s.title)}"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L9,3 z" fill="#{TEAL}"/></marker></defs><rect width="1600" height="900" fill="#{NAVY}"/>']
    for sh in s.shapes:
        if sh['kind']=='rect':
            shapes.append(f'<rect x="{sh["x"]}" y="{sh["y"]}" width="{sh["w"]}" height="{sh["h"]}" rx="{sh["radius"]}" fill="#{sh["fill"]}" stroke="#{sh["line"] if sh["line"] else sh["fill"]}"/>')
        elif sh['kind']=='line':
            shapes.append(f'<line x1="{sh["x"]}" y1="{sh["y"]}" x2="{sh["x2"]}" y2="{sh["y2"]}" stroke="#{sh["color"]}" stroke-width="{sh["width"]}"'+(' marker-end="url(#arrow)"' if sh['arrow'] else '')+'/>')
        else:
            anchor={'left':'start','center':'middle','right':'end'}[sh['align']]
            x=sh['x']+({'left':0,'center':sh['w']/2,'right':sh['w']}[sh['align']])
            shapes.append(f'<text x="{x}" y="{sh["y"]+sh["size"]*.92}" font-family="Arial,sans-serif" font-size="{sh["size"]}" fill="#{sh["color"]}" font-weight="{700 if sh["bold"] else 400}" text-anchor="{anchor}">')
            for j,line in enumerate(sh['lines']): shapes.append(f'<tspan x="{x}" dy="{0 if j==0 else sh["size"]*1.2}">{html.escape(line)}</tspan>')
            shapes.append('</text>')
    return ''.join(shapes)+'</svg>'

for i,s in enumerate(slides,1): (OUT/f'slide-{i:02d}.svg').write_text(svg(s),encoding='utf-8')
preview='<!doctype html><meta charset="utf-8"><title>IoT presentation preview</title><style>body{margin:0;padding:30px;background:#e8edf3;font:18px Arial}h1{margin:0 0 8px;font-size:28px}p{margin:0 0 22px;color:#456}main{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}section{min-width:0}svg{display:block;width:100%;box-shadow:0 3px 12px #0002;border-radius:6px}label{display:block;padding:7px 0;font-size:15px;color:#234}</style><h1>HỆ THỐNG IoT PHÁT HIỆN HƠI CỒN</h1><p>9 slide • 10 phút • Có ghi chú thuyết trình trong PowerPoint</p><main>'
for i,s in enumerate(slides,1): preview+='<section>'+svg(s)+f'<label>{i:02d}. {html.escape(s.title)} · {s.seconds} giây</label></section>'
(OUT/'preview.html').write_text(preview+'</main>',encoding='utf-8')
print_html='<!doctype html><meta charset="utf-8"><title>Báo cáo IoT</title><style>@page{size:16in 9in;margin:0}html,body{margin:0}section{width:16in;height:9in;break-after:page}section:last-child{break-after:auto}svg{display:block;width:100%;height:100%}</style>'
(OUT/'slides-print.html').write_text(print_html+''.join('<section>'+svg(s)+'</section>' for s in slides),encoding='utf-8')
notes=['KỊCH BẢN THUYẾT TRÌNH 10 PHÚT','Dự án: Hệ thống IoT phát hiện hơi cồn - ESP32, MQ-3, Blynk','Tổng 600 giây, gồm 90 giây demo. Lời nói gợi ý; điều chỉnh theo tốc độ trình bày.','']
elapsed=0
for i,s in enumerate(slides,1):
    end=elapsed+s.seconds
    notes.extend([f'SLIDE {i}: {s.title}',f'{elapsed//60:02d}:{elapsed%60:02d} – {end//60:02d}:{end%60:02d} ({s.seconds} giây)',s.notes,''])
    elapsed=end
(OUT/'Ghi_chu_thuyet_trinh_10_phut.txt').write_text('\n'.join(notes),encoding='utf-8')
(OUT/'deck-model.json').write_text(json.dumps([{'title':s.title,'seconds':s.seconds,'shapes':s.shapes} for s in slides],ensure_ascii=False),encoding='utf-8')

# Verify XML parsing, package relationships and accidental secret disclosure.
import xml.etree.ElementTree as ET
import posixpath
for name,content in files.items(): ET.fromstring(content)
for name,content in files.items():
    if not name.endswith('.rels'): continue
    folder='' if name=='_rels/.rels' else posixpath.dirname(posixpath.dirname(name))
    for rel in ET.fromstring(content):
        target=posixpath.normpath(posixpath.join(folder,rel.attrib['Target']))
        assert target in files,(name,target)
secret_file=OUT.parent/'include/secrets.h'
if secret_file.exists():
    import re
    secret_values=re.findall(r'^#define\s+(?:BLYNK_AUTH_TOKEN|WIFI_PASSWORD)\s+"([^"\r\n]+)"',secret_file.read_text(encoding='utf-8'),re.M)
    for value in secret_values:
        for name,content in files.items(): assert value not in content,('Secret in deck',name)
print(json.dumps({'pptx':str(pptx),'slides':len(slides),'seconds':sum(s.seconds for s in slides),'notes_slides':9,'xml_parts_checked':len(files),'sha256':hashlib.sha256(pptx.read_bytes()).hexdigest()},ensure_ascii=False))
