# Quản lý phòng mạch tư – Flask + MySQL

Bài tập lớn môn Công nghệ phần mềm, Đề tài 1. Cấu trúc theo project mẫu `saleapp` của thầy.

## Tiến độ

| Sprint | Nội dung | Trạng thái |
| --- | --- | --- |
| 1 | Đăng nhập; Yêu cầu 5: thay đổi quy định, quản lý thuốc, quản lý đơn vị (Flask-Admin) | Xong |
| 2 | Yêu cầu 1: đăng ký khám online (MH02), lập danh sách khám tại quầy (MH03), gửi SMS | Xong |
| 3 | Yêu cầu 2 + 3: lập phiếu khám, kê đơn, lịch sử bệnh (MH04); thanh toán, in hóa đơn (MH05) | Xong |
| 4 | Yêu cầu 4: thống kê doanh thu BM4.1, sử dụng thuốc BM4.2 (MH06, trang /admin) | Xong |

## Cài đặt

1. Mở thư mục `phongmach` bằng PyCharm (hoặc VS Code), tạo virtualenv rồi cài thư viện:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Mở `pmapp/__init__.py`, sửa `MAT_KHAU_MYSQL = 'root'` thành mật khẩu root MySQL của bạn.
3. Tạo CSDL, chọn **một** trong hai cách:
   - Đã chạy `phongmach.sql` trong MySQL Workbench thì bỏ qua bước này.
   - Hoặc tạo database rỗng `CREATE DATABASE phongmach CHARACTER SET utf8mb4;` rồi chạy `python -m pmapp.models` để tạo bảng và dữ liệu mẫu.
4. (Nên làm) Tạo dữ liệu mẫu để chạy thử và để báo cáo thống kê có số liệu: `python -m pmapp.du_lieu_mau`
   - Tạo 60 bệnh nhân, lịch sử khám + hóa đơn 2 tháng gần nhất.
   - Hôm nay: 4 bệnh nhân chờ bác sĩ khám, 2 bệnh nhân chờ thu ngân thu tiền.
   - Ngày mai: 3 bệnh nhân đăng ký online chờ y tá lập danh sách.
5. Chạy web: `python -m pmapp.index` (trong PyCharm có thể bấm Run file `pmapp/index.py`).
6. Mở http://127.0.0.1:5000

## Tài khoản mẫu (mật khẩu đều là `123456`)

| Tên đăng nhập | Vai trò | Sau khi đăng nhập |
| --- | --- | --- |
| admin | Quản trị viên | /admin: Quy định, Thuốc, Đơn vị thuốc, Thống kê (MH06, MH07) |
| yta | Y tá | /danh-sach-kham (MH03) |
| bacsi | Bác sĩ | /kham-benh (MH04) |
| thungan | Thu ngân | /thanh-toan (MH05) |

Bệnh nhân không cần đăng nhập: vào trang chủ http://127.0.0.1:5000 để đăng ký khám online (MH02).

## Kịch bản chạy thử (demo cho thầy)

1. **Bệnh nhân** (chưa đăng nhập): trang chủ → điền thông tin, chọn ngày mai → Đăng ký. Bên cạnh ngày khám hiện số chỗ còn lại (QĐ1: tối đa 40).
2. **yta**: chọn ngày mai → thấy bệnh nhân online vừa đăng ký. Nhập SĐT → Tìm (bệnh nhân cũ tự điền thông tin) → Thêm. Bấm **Hoàn tất danh sách** → tin SMS in ra cửa sổ Run.
3. **bacsi**: chọn bệnh nhân bên trái → xem Lịch sử bệnh → nhập triệu chứng, dự đoán bệnh → chọn thuốc, số lượng, cách dùng → Thêm → Lưu phiếu khám.
4. **thungan**: chọn bệnh nhân → xem hóa đơn (tiền khám lấy từ quy định + tiền thuốc) → Xác nhận thanh toán → In hóa đơn.
5. **admin**: Thống kê → chọn tháng → bảng BM4.1, BM4.2 kèm biểu đồ. Quy định → sửa tiền khám → thu ngân thấy tiền khám mới.

## Gửi SMS thật bằng Twilio (tùy chọn)

Mặc định SMS là **giả lập**: nội dung tin nhắn in ra cửa sổ Run của PyCharm, lịch khám vẫn được đánh dấu "Đã gửi".
Muốn gửi thật: `pip install twilio`, rồi đặt 3 biến môi trường `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`,
`TWILIO_FROM` (số Twilio cấp) trong Run Configuration của PyCharm. Tài khoản Twilio dùng thử chỉ gửi được tới số đã xác minh.

## Cấu trúc

```text
phongmach/
├── requirements.txt
├── phongmach.sql          # script tạo CSDL + dữ liệu mẫu
└── pmapp/
    ├── __init__.py        # app, db, login (cấu hình kết nối MySQL)
    ├── models.py          # các lớp Entity; chạy trực tiếp để tạo bảng + dữ liệu mẫu
    ├── dao.py             # các hàm truy vấn CSDL
    ├── index.py           # các route của website; chạy file này để mở web
    ├── admin.py           # trang quản trị Flask-Admin (Yêu cầu 4, 5)
    ├── utils.py           # @yeu_cau_vai_tro, định dạng tiền, gửi SMS
    ├── du_lieu_mau.py     # tạo dữ liệu mẫu để chạy thử
    ├── static/
    │   ├── css/style.css  # giao diện theo mockup MockFlow
    │   └── js/            # draw.js (Chart.js), script.js (tìm BN, kê đơn, số chỗ)
    └── templates/
        ├── layout/        # base.html, header.html, footer.html
        ├── admin/         # index.html, thong_ke.html (MH06)
        ├── login.html     # MH01
        ├── index.html     # MH02 đăng ký khám online
        ├── danh_sach_kham.html  # MH03
        ├── kham_benh.html       # MH04
        ├── thanh_toan.html      # MH05
        └── 403.html
```

## Lỗi thường gặp

- `Access denied for user 'root'`: sai `MAT_KHAU_MYSQL` trong `pmapp/__init__.py`.
- `Unknown database 'phongmach'`: chưa tạo CSDL (bước 3).
- `'cryptography' package is required`: chạy `pip install cryptography`.
- `No module named 'pmapp'`: phải chạy lệnh từ thư mục `phongmach` (thư mục chứa `pmapp`), dùng `python -m pmapp.index`.
- Vào /admin báo 404: phải chạy bằng `pmapp/index.py` (file này nạp trang admin), không chạy file khác.
