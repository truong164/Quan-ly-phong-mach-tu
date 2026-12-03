
import random
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from pmapp import app, dao, db
from pmapp.models import (BenhNhan, ChiTietDonThuoc, DanhSachKham, HoaDon, LichKham, NguoiDung, PhieuKham,
                          Thuoc)

HO = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Võ', 'Đặng', 'Bùi', 'Đỗ', 'Ngô']
DEM_NAM = ['Văn', 'Minh', 'Quốc', 'Đức', 'Thành', 'Hữu']
DEM_NU = ['Thị', 'Ngọc', 'Thu', 'Mỹ', 'Thanh', 'Kim']
TEN_NAM = ['An', 'Bình', 'Cường', 'Dũng', 'Hùng', 'Khoa', 'Long', 'Nam', 'Phúc', 'Tài', 'Tuấn', 'Vinh']
TEN_NU = ['Anh', 'Chi', 'Dung', 'Hà', 'Hạnh', 'Lan', 'Linh', 'Mai', 'Ngân', 'Oanh', 'Trang', 'Vy']
DIA_CHI = ['Q.1, TP.HCM', 'Q.3, TP.HCM', 'Q.5, TP.HCM', 'Q.7, TP.HCM', 'Q.10, TP.HCM', 'Bình Thạnh, TP.HCM',
           'Gò Vấp, TP.HCM', 'Thủ Đức, TP.HCM', 'Tân Bình, TP.HCM', 'Nhà Bè, TP.HCM']
BENH = [('Sốt, đau họng, nuốt vướng', 'Viêm họng cấp'),
        ('Ho khan 3 ngày, sổ mũi', 'Viêm mũi họng'),
        ('Ho có đờm, sốt nhẹ', 'Viêm phế quản'),
        ('Đau thượng vị, ợ chua', 'Viêm dạ dày'),
        ('Tiêu chảy 2 ngày, đau bụng', 'Rối loạn tiêu hóa'),
        ('Nhức đầu, chóng mặt', 'Rối loạn tiền đình'),
        ('Ngứa mắt, chảy nước mắt', 'Viêm kết mạc dị ứng'),
        ('Hắt hơi, ngứa mũi buổi sáng', 'Viêm mũi dị ứng'),
        ('Đau đầu, huyết áp 150/95', 'Tăng huyết áp'),
        ('Mệt mỏi, sốt 38.5 độ', 'Sốt siêu vi')]
CACH_DUNG = ['Ngày 2 lần, sau ăn', 'Ngày 3 lần, sau ăn', 'Ngày 1 lần, buổi sáng', 'Uống khi sốt trên 38.5 độ',
             'Ngày 3 lần, mỗi lần 5ml', 'Nhỏ mắt ngày 3 lần']


def tao_benh_nhan(rnd, so_luong):
    ds = []
    for i in range(so_luong):
        nam = rnd.random() < 0.5
        ho_ten = ' '.join([rnd.choice(HO), rnd.choice(DEM_NAM if nam else DEM_NU),
                           rnd.choice(TEN_NAM if nam else TEN_NU)])
        ds.append(BenhNhan(ho_ten=ho_ten, gioi_tinh='Nam' if nam else 'Nữ', nam_sinh=rnd.randint(1950, 2018),
                           dia_chi=rnd.choice(DIA_CHI), so_dien_thoai=f'09{10000000 + i * 7919:08d}'))
    db.session.add_all(ds)
    return ds


def tao_phieu_kham(rnd, lk, bac_si, ds_thuoc):
    trieu_chung, du_doan = rnd.choice(BENH)
    pk = PhieuKham(lich_kham=lk, bac_si=bac_si, ngay_kham=lk.ngay_kham, trieu_chung=trieu_chung,
                   du_doan_benh=du_doan)
    for t in rnd.sample(ds_thuoc, rnd.randint(1, 3)):
        so_luong = rnd.randint(6, 20) if t.don_vi.ten == 'Viên' else rnd.randint(1, 2)
        pk.chi_tiet.append(ChiTietDonThuoc(thuoc=t, so_luong=so_luong, cach_dung=rnd.choice(CACH_DUNG),
                                           don_gia=t.don_gia))
    db.session.add(pk)
    return pk


def tao_hoa_don(rnd, pk, thu_ngan, tien_kham):
    tien_thuoc = sum((ct.so_luong * ct.don_gia for ct in pk.chi_tiet), Decimal(0))
    gio = datetime.combine(pk.ngay_kham, time(rnd.randint(8, 16), rnd.randint(0, 59)))
    db.session.add(HoaDon(phieu_kham=pk, thu_ngan=thu_ngan, ngay_thanh_toan=gio, tien_kham=tien_kham,
                          tien_thuoc=tien_thuoc, tong_tien=tien_kham + tien_thuoc))


def tao_du_lieu():
    if BenhNhan.query.first():
        print('CSDL đã có bệnh nhân, bỏ qua để không tạo trùng dữ liệu.')
        return

    y_ta = NguoiDung.query.filter_by(username='yta').first()
    bac_si = NguoiDung.query.filter_by(username='bacsi').first()
    thu_ngan = NguoiDung.query.filter_by(username='thungan').first()
    if not (y_ta and bac_si and thu_ngan):
        print('Thiếu tài khoản yta/bacsi/thungan. Hãy chạy phongmach.sql hoặc python -m pmapp.models trước.')
        return

    rnd = random.Random(2026)
    ds_thuoc = Thuoc.query.all()
    tien_kham = dao.tien_kham()
    benh_nhan = tao_benh_nhan(rnd, 60)
    hom_nay = date.today()

    for lui in range(60, 0, -1):
        ngay = hom_nay - timedelta(days=lui)
        if ngay.weekday() == 6:  # Chu nhat nghi
            continue
        dsk = DanhSachKham(ngay_kham=ngay, y_ta=y_ta, trang_thai=DanhSachKham.DA_HOAN_TAT)
        db.session.add(dsk)
        for bn in rnd.sample(benh_nhan, rnd.randint(3, 8)):
            lk = LichKham(benh_nhan=bn, danh_sach_kham=dsk, ngay_kham=ngay, da_gui_sms=True,
                          hinh_thuc=rnd.choice([LichKham.ONLINE, LichKham.TAI_QUAY]),
                          trang_thai=LichKham.DA_THANH_TOAN)
            db.session.add(lk)
            tao_hoa_don(rnd, tao_phieu_kham(rnd, lk, bac_si, ds_thuoc), thu_ngan, tien_kham)

    dsk = DanhSachKham(ngay_kham=hom_nay, y_ta=y_ta, trang_thai=DanhSachKham.DA_HOAN_TAT)
    db.session.add(dsk)
    for i, bn in enumerate(benh_nhan[:6]):
        lk = LichKham(benh_nhan=bn, danh_sach_kham=dsk, ngay_kham=hom_nay, da_gui_sms=True,
                      hinh_thuc=LichKham.ONLINE if i % 2 == 0 else LichKham.TAI_QUAY,
                      trang_thai=LichKham.TRONG_DANH_SACH)
        db.session.add(lk)
        if i >= 4:
            tao_phieu_kham(rnd, lk, bac_si, ds_thuoc)
            lk.trang_thai = LichKham.DA_KHAM

    for bn in benh_nhan[6:9]:
        db.session.add(LichKham(benh_nhan=bn, ngay_kham=hom_nay + timedelta(days=1), hinh_thuc=LichKham.ONLINE,
                                trang_thai=LichKham.DA_DANG_KY))

    db.session.commit()
    print(f'Đã tạo {len(benh_nhan)} bệnh nhân, {HoaDon.query.count()} hóa đơn, '
          f'{LichKham.query.count()} lịch khám.')


if __name__ == '__main__':
    with app.app_context():
        tao_du_lieu()
