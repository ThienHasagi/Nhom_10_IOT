# MQ-3: dieu khien va canh bao qua Blynk

## Mã nguồn và tài liệu trong kho GitHub

- Firmware: [`src/main.cpp`](src/main.cpp), [`include/measurement.h`](include/measurement.h), cấu hình [`platformio.ini`](platformio.ini).
- Sơ đồ mạch mới nhất: [`hardware/So_do_mach_IoT_moi_nhat.pdf`](hardware/So_do_mach_IoT_moi_nhat.pdf).
- Bài thuyết trình 8 slide: [`presentation/Bao_cao_IoT_ESP32_MQ3_Blynk_10_phut.pptx`](presentation/Bao_cao_IoT_ESP32_MQ3_Blynk_10_phut.pptx); có bản PDF và ghi chú trong cùng thư mục.
- Cập nhật mạng demo ngày 19/11/2026: firmware được đổi sang điểm phát điện thoại, nạp thành công và Blynk API xác nhận Online tại thời điểm kiểm tra. Các đoạn nhật ký bên dưới ghi lại những lần bàn giao/kiểm tra trước đó, không phải trạng thái trực tiếp hiện tại.

### Dùng trên máy khác

1. Cài VS Code và PlatformIO, mở thư mục dự án.
2. Sao chép `include/secrets.example.h` thành `include/secrets.h`; điền template, token thiết bị Blynk và Wi-Fi của bạn. ESP32 dùng Wi-Fi 2,4 GHz; điện thoại vẫn có thể cung cấp Internet di động 4G/5G.
3. Chạy `pio run` để build. Trước khi upload, kiểm tra lại cổng USB: COM5 là cổng đã dùng trên máy bàn giao và có thể khác trên máy mới.

`include/secrets.h`, thư mục build `.pio/`, bản sao flash `backups/` và các bản PowerPoint/PDF tạm không được đưa lên GitHub. Mật khẩu/token được giữ riêng trên máy; file cấu hình mẫu dùng các giá trị thay thế.

**Cập nhật 17/11/2026:** đã nạp firmware mới theo sự đồng ý của người dùng và xác nhận **MayDoCon Online** bằng API Blynk Cloud. Serial ghi `WiFi connected`, `Ready (ping: 95ms)` và `Blynk connected; requesting V0/V2`. Cloud đọc được V1=0, V4=1, V5=320 tại thời điểm kiểm tra; ngưỡng V2 hiện do cloud điều khiển (lần đọc cuối 127). Chưa thử push notification trên điện thoại. Driver Silicon Labs 11.5.0.417, cổng **COM5**.

**Cấu hình tài khoản Blynk mới đã thực hiện trực tiếp trên web theo yêu cầu:**

- Template: `New Template`, ID `TMPL6oPL9cE6S`, template nội bộ `2633313`.
- Đã tạo và lưu V0–V5 đúng bảng bên dưới; ngưỡng mặc định 50 và V0 mặc định 1.
- Đã tạo thiết bị `MayDoCon`; trạng thái hiện tại Offline. Đã cập nhật Template ID, Template Name và Auth Token mới vào `include/secrets.h` mà không xuất token ra log.
- Đã tạo event `canh_bao_nong_do_con`, loại Warning; bật Notifications, chọn Push tới Device Owner; bật hiển thị device Timeline và app home screen, chọn giới hạn thông báo một phút. Chưa phát event thử, chưa xác nhận điện thoại đã cấp quyền hoặc nhận được push.
- Đã lưu và áp dụng dashboard WEB: Switch V0 (ON=1/OFF=0), Slider V2, Label V1, Label V4, Label V3. V4: 0=TẮT, 1=BẬT; V3: 0=không cảnh báo, 255=cảnh báo. Giá trị cũ không có nghĩa thiết bị đang online hoặc đang đo.
- Mục App Dashboard trên web yêu cầu thiết kế trong Blynk.App: đăng nhập cùng tài khoản, bật Developer Mode (biểu tượng ở phía trên), chọn `New Template`, thêm Button dạng Switch V0, hiển thị V1, Slider V2 và LED V3. Dashboard web không tự trở thành dashboard mobile.
- Đã cập nhật Wi-Fi `Thang 5G` và mật khẩu do người dùng cung cấp vào `secrets.h`, build và nạp thành công. ESP32 đã kết nối mạng và Blynk. Laptop có thể kết nối SSID này ở 5 GHz trong khi ESP32 dùng 2,4 GHz.
- Đã đọc chip thực tế: ESP32-D0WD-V3 rev v3.1, crystal 40 MHz, flash 4 MB, MAC 48:e7:29:b2:c4:9c. Nhãn module WROOM trên vỏ chưa được kiểm tra trực quan.
- Đã sao lưu toàn bộ flash cũ: `backups/esp32-original-4mb.bin` (4.194.304 byte), SHA256 và thông tin lần nạp trong `backups/manifest.json`. Lần đọc 460800 baud bị lỗi truyền; đọc lại toàn bộ ở 115200 thành công. Upload cũng dùng 115200 và esptool báo `Hash of data verified`. Không xóa toàn flash hoặc thay eFuse.
- Bằng chứng: `tools/upload.log`, `tools/new-firmware-serial.txt` (đã che thông tin đăng nhập), `tools/blynk-status.json`, `tools/cloud-values.json`. Cổng Serial đã đóng sau khi kiểm tra. Cửa sổ Blynk không có sẵn trong lần xác minh cuối nên trạng thái Online và dữ liệu được đối chiếu bằng HTTPS API chính thức.

Day la firmware moi duoc phat trien tu file ban giao; da nap len ESP32 theo su dong y cua nguoi dung. Ban sao flash firmware cu duoc luu rieng trong `backups/`. Profile `esp32dev` va COM5 da duoc doi chieu voi chip/flash thuc te.

## Chuc nang

- V0 bat/tat phep do. Tat se dung doc MQ-3, tat LED GPIO26 va LED V3; Wi-Fi/Blynk van chay de nhan lenh bat lai. Khong cat nguon ESP32, LCD hay bo nung MQ-3.
- Giu trang thai bat/tat va nguong trong NVS qua mat dien. Lan dau mac dinh bat, nguong 50; khi ket noi Blynk thi V0/V2 tren cloud co quyen thay doi trang thai da luu.
- Doc trung binh 16 mau moi 500 ms. Vuot nguong tao mot event cho moi dot canh bao; hysteresis 5 don vi de tranh nhap nhay. Vi du nguong 50: bat khi chi so >50, xoa canh bao khi <=45.
- Luu toi da 16 canh bao cho gui trong NVS, ke ca offline. Hang doi day se bo canh bao MOI va tang bo dem dropped trong Serial. Tat phep do khong xoa canh bao cu dang cho gui.
- Thu gui toi da mot event moi 60 giay. Khong gui lap lai lien tuc cho mot dot vuot nguong. Dot moi trong thoi gian cho duoc xep hang.
- LCD ghi du 16 ky tu, khong con escape NUL trong don vi.

V1 van giu gia tri so theo cong thuc ban giao: `max(0, (ADC - 1500) * 16 / 100)` voi phep chia nguyen. Doi nhan thanh **Chi so MQ-3**, khong dung mg/100ml, BAC hoac muc "An toan". Chua co du lieu hieu chuan chung minh nong do con trong mau. Thuat toan khong co trang thai lam nong/kiem tra loi cam bien; can danh gia phan cung va hieu chuan rieng.

## Cau hinh Blynk

Su dung template/device cua file ban giao, hoac thay thong tin device trong `include/secrets.h`. File nay da duoc tao cuc bo tu file ban giao va nam trong `.gitignore`; khong chia se token/mat khau. `secrets.example.h` la mau khi chuyen project sang may khac.

1. Trong Blynk.Console, mo dung Template -> Datastreams va tao/kiem tra:

| Pin | Kieu | Min..Max | Vai tro |
| --- | --- | --- | --- |
| V0 | Integer | 0..1 | Lenh bat/tat do; dat gia tri ban dau 1 neu muon tu do |
| V1 | Integer | 0..500 | Chi so MQ-3 chua hieu chuan; bo don vi mg/100ml cu |
| V2 | Integer | 0..500 | Nguong chi so; dat gia tri ban dau 50 |
| V3 | Integer | 0..255 | LED canh bao |
| V4 | Integer | 0..1 | Trang thai phep do do firmware bao lai |
| V5 | Integer | 0..4095 | Gia tri ADC trung binh |

2. Tren Blynk app, chon dung device, vao che do sua dashboard:
   - Them Button gan V0, che do **Switch**, OFF=0 va ON=1. Khong dung Push.
   - Them Slider gan V2, buoc 1, mac dinh 50.
   - Them Value Display gan V1, ten `Chi so MQ-3`, va V5 neu can xem ADC.
   - Them LED gan V3; them Value Display/LED gan V4 de phan biet lenh V0 voi trang thai thiet bi phan hoi.
   - V1/V5 co the con gia tri cu khi tat/offline. Luon xem V4 va trang thai Online cua device; gia tri cu khong phai phep do hien tai.

3. Template -> Events, tao/kiem tra event:
   - Ten: `Canh bao vuot nguong MQ3`.
   - Event Code: **`canh_bao_nong_do_con`** (phai trung tung ky tu voi firmware).
   - Type: Warning hoac Critical tuy nhu cau.
   - Bat **Show event on the Timeline**.
   - Trong cai dat Notifications cua event, bat push notification, chon nguoi nhan co quyen truy cap device. Kiem tra gioi han tan suat/thong bao trong tai khoan.
   - Luu/ap dung thay doi template theo giao dien tai khoan.

4. Tren dien thoai: dang nhap tai khoan co quyen vao device va cho phep Blynk gui thong bao trong cai dat he dieu hanh. Thu ca khi app dang o nen.

5. Khi canh bao duoc cloud tiep nhan: xem lai trong **Timeline cua device** tren app hoac Blynk.Console. Day la lich su tren Blynk cloud, khong phai file luu vinh vien tren bo nho dien thoai. Thoi gian luu va tinh nang xem/xuat phu thuoc goi dich vu; can kiem tra tai khoan thuc te.

Khong co ket noi tai khoan Blynk trong phien lam viec nay; cac buoc tren chua duoc thuc hien tren cloud hay dien thoai cua ban.

## Gioi han gui va luu canh bao

- Blynk hien tai cong bo gioi han thong thuong 100 event/ngay/device; goi Enterprise co the khac. Gian cach 60 giay KHONG bao dam nam duoi han muc ngay neu co nhieu dot vuot nguong. Firmware chua quan ly han muc ngay hoac canh bao dai han.
- `Blynk.logEvent()` khong cung cap xac nhan tung event da vao Timeline. Firmware xoa muc khoi hang doi sau loi goi API. Mat mang dung luc gui, cloud tu choi hoac het quota van co the mat event. Mat dien giua gui va luu hang doi co the lam gui trung khi khoi dong lai. Khong cam ket giao nhan day du/duy nhat.
- Khi offline, thoi gian Timeline la luc cloud nhan sau khi ket noi lai. Mo ta event co UTC epoch neu da dong bo NTP; neu chua, chi co boot ID va uptime luc phat hien. Khong tu suy ra thoi gian lich chinh xac cho mau offline chua dong bo gio.
- Tat tren app khi ESP32 offline khong co hieu luc ngay; khi ket noi lai firmware moi nhan V0 da dong bo. Tat phep do khong huy cac event lich su dang cho gui.
- TCP connect duoc dat timeout 1 giay va thu lai moi 15 giay. DNS, TCP va thu vien van co the lam cham vong lap; day chua phai he thong real-time.
- Ket noi Blynk giu adapter TCP nhu code ban giao; chua nang cap TLS.

## Build va trien khai

Da co PlatformIO va toolchain ESP32 tren laptop. Sau khi duoc dong y, da cai Blynk 1.4.0, phu thuoc BlynkNcpDriver 0.7.0 va LiquidCrystal_I2C 1.1.4. Build da thanh cong; thu vien LCD co canh bao deprecated cac hang B00000001/B00000100, khong ngan build.

De build lai trong PowerShell tai D:\IOT:

```powershell
& "$env:USERPROFILE/.platformio/penv/Scripts/pio.exe" run
```

Lenh nay chi build, khong upload. Khong them `--target upload` cho den khi xac nhan board/flash/COM, xu ly driver CP2102 va duoc phep thay firmware.

Driver CP2102 da duoc cai, COM5 trang thai OK. Serial Monitor duoc cau hinh 115200, DTR/RTS=0 nhung van khong bao dam mo cong se khong reset voi moi driver/mach. Can thong bao va duoc dong y truoc khi mo cong.

Firmware moi ghi NVS de luu trang thai/hang doi. Da co ban sao toan flash truoc khi nap trong `backups/esp32-original-4mb.bin`; khong cong khai file nay vi co the chua thong tin dang nhap.

## Kiem thu chap nhan sau khi nap duoc phep

1. Online, V0=0: V4=0, LED tat, LCD bao TAT, Serial dung cac dong mau moi; Blynk van online.
2. V0=1: V4=1, ADC/chi so cap nhat, LCD bao DANG DO. Xac nhan gia tri tren dien thoai va Serial.
3. Dat nguong thap hon chi so hien tai: LED sang, event co dung gia tri/nguong, co push va Timeline. Khoi phuc nguong 50 sau thu nghiem.
4. Giu tren nguong: khong tao event moi cho cung mot dot. Ha xuong nguong tru 5 roi tang lai: tao dot moi; neu trong 60 giay thi cho trong hang doi.
5. Tat V0 trong luc canh bao: LED tat ngay khi ESP32 nhan lenh; khong tao them canh bao tu phep do. Cac event cu van co the duoc gui.
6. Mat Internet nhung con Wi-Fi, va mat Wi-Fi hoan toan: phep do cuc bo van tiep tuc neu dang bat. Khoi phuc mang: thu gui hang doi; kiem tra mo ta thoi gian canh bao.
7. Khi duoc phep thu reset/mat nguon: xac nhan trang thai tat/nguong/hang doi con luu; khi Blynk ket noi lai thi V0/V2 cloud co the ghi de.
8. Kiem tra thong bao khi app o nen, quyen notification, nguoi nhan, quota, va Timeline tren dien thoai thuc te.

## Kiem tra da thuc hien tren laptop

- Parse cau hinh project bang `pio project config --json-output`.
- Bien dich kiem tra `tests/measurement_compile.cpp` bang toolchain ESP32, `-std=c++11 -Wall -Wextra -Werror -fsyntax-only`: 10 static assertions cho cong thuc/ngat nguong/hysteresis.
- Build toan bo firmware thanh cong: RAM 50.324 / 327.680 byte (15,4%), flash ung dung 1.042.977 / 1.310.720 byte (79,6%) theo profile esp32dev. Day la gioi han profile build, khong phai ket qua doc flash chip thuc te.
- Binary: `.pio/build/esp32dev/firmware.bin` (1.057.488 byte). Da upload thanh cong va esptool xac minh hash. Da xac nhan Wi-Fi/Blynk/ADC qua Serial va cloud; chua xac nhan LCD truc quan hoac push tren dien thoai.
- Driver CP210x 11.5.0.417: INF `oem101.inf`, IsSigned=True; PnP OK; pyserial liet ke COM5, VID:PID=10C4:EA60, serial=0001. Chi liet ke, chua mo cong.
- Nguon driver: Microsoft Update Catalog, update ID `32293688-4758-4334-98c0-7d634cf3c59e`. Giu goi CAB va INF/CAT trong `tools/cp210x/`; SHA256 CAB: `7EA8A03769A05C7BB78718C360B5079BE354ED6437623408D51B9C1E8F5A122A`.

## Tai lieu doi chieu

- https://docs.blynk.io/en/blynk-library-firmware-api/log-event
- https://docs.blynk.io/en/blynk.console/templates/events/custom-events/events-general-setting
- https://docs.blynk.io/en/blynk.console/templates/events
- https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html
