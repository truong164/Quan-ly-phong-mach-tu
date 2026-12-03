from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import (Boolean, CheckConstraint, Column, Date, DateTime, ForeignKey, Integer, Numeric,
                        String, Text, UniqueConstraint)
from sqlalchemy.orm import relationship

from pmapp import app, db


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)



class VaiTro(BaseModel):
    __tablename__ = 'vai_tro'

    Y_TA = 'Y_TA'
    BAC_SI = 'BAC_SI'
    THU_NGAN = 'THU_NGAN'
    QUAN_TRI = 'QUAN_TRI'

    ma = Column(String(20), nullable=False, unique=True)
    ten = Column(String(50), nullable=False)

    def __str__(self):
        return self.ten


class QuyDinh(BaseModel):
    __tablename__ = 'quy_dinh'

    ma = Column(String(50), nullable=False, unique=True)
    ten = Column(String(255), nullable=False)
    gia_tri = Column(String(50), nullable=False)

    def __str__(self):
        return self.ten


class DonVi(BaseModel):
    __tablename__ = 'don_vi'

    ten = Column(String(20), nullable=False, unique=True)
    thuoc = relationship('Thuoc', backref='don_vi', lazy=True)

    def __str__(self):
        return self.ten


class Thuoc(BaseModel):
    __tablename__ = 'thuoc'
    __table_args__ = (CheckConstraint('don_gia >= 0'),)

    ten = Column(String(100), nullable=False, unique=True)
    don_gia = Column(Numeric(12, 0), nullable=False)
    don_vi_id = Column(Integer, ForeignKey(DonVi.id), nullable=False)

    def __str__(self):
        return self.ten



class NguoiDung(BaseModel, UserMixin):
    __tablename__ = 'nguoi_dung'

    ho_ten = Column(String(100), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    vai_tro_id = Column(Integer, ForeignKey(VaiTro.id), nullable=False)
    active = Column(Boolean, nullable=False, default=True)

    vai_tro = relationship('VaiTro', lazy='joined')

    @property
    def is_active(self):
        return bool(self.active)

    def la(self, *ma_vai_tro):
        """current_user.la('QUAN_TRI') -> True/False"""
        return self.vai_tro is not None and self.vai_tro.ma in ma_vai_tro

    def __str__(self):
        return self.ho_ten


class BenhNhan(BaseModel):
    __tablename__ = 'benh_nhan'

    GIOI_TINH = ['Nam', 'Nữ', 'Khác']

    ho_ten = Column(String(100), nullable=False)
    gioi_tinh = Column(String(10), nullable=False)
    nam_sinh = Column(Integer, nullable=False)
    dia_chi = Column(String(255))
    so_dien_thoai = Column(String(15), nullable=False, unique=True)

    lich_kham = relationship('LichKham', backref='benh_nhan', lazy=True)

    def __str__(self):
        return self.ho_ten



class DanhSachKham(BaseModel):
    __tablename__ = 'danh_sach_kham'

    DANG_LAP = 'DANG_LAP'
    DA_HOAN_TAT = 'DA_HOAN_TAT'

    ngay_kham = Column(Date, nullable=False, unique=True)
    trang_thai = Column(String(20), nullable=False, default=DANG_LAP)
    y_ta_id = Column(Integer, ForeignKey(NguoiDung.id), nullable=False)

    y_ta = relationship('NguoiDung')
    lich_kham = relationship('LichKham', backref='danh_sach_kham', lazy=True, order_by='LichKham.id')

    @property
    def da_hoan_tat(self):
        return self.trang_thai == self.DA_HOAN_TAT


class LichKham(BaseModel):
    __tablename__ = 'lich_kham'
    __table_args__ = (UniqueConstraint('benh_nhan_id', 'ngay_kham'),)


    ONLINE = 'ONLINE'
    TAI_QUAY = 'TAI_QUAY'

    DA_DANG_KY = 'DA_DANG_KY'
    TRONG_DANH_SACH = 'TRONG_DANH_SACH'
    DA_KHAM = 'DA_KHAM'
    DA_THANH_TOAN = 'DA_THANH_TOAN'
    DA_HUY = 'DA_HUY'

    benh_nhan_id = Column(Integer, ForeignKey(BenhNhan.id), nullable=False)
    danh_sach_kham_id = Column(Integer, ForeignKey(DanhSachKham.id), nullable=True)
    ngay_kham = Column(Date, nullable=False)
    hinh_thuc = Column(String(20), nullable=False)
    trang_thai = Column(String(20), nullable=False, default='DA_DANG_KY')
    da_gui_sms = Column(Boolean, nullable=False, default=False)

    phieu_kham = relationship('PhieuKham', backref='lich_kham', uselist=False)

    @property
    def ten_hinh_thuc(self):
        return 'Online' if self.hinh_thuc == self.ONLINE else 'Tại quầy'


class PhieuKham(BaseModel):
    __tablename__ = 'phieu_kham'

    lich_kham_id = Column(Integer, ForeignKey(LichKham.id), nullable=False, unique=True)
    bac_si_id = Column(Integer, ForeignKey(NguoiDung.id), nullable=False)
    ngay_kham = Column(Date, nullable=False)
    trieu_chung = Column(Text, nullable=False)
    du_doan_benh = Column(String(255), nullable=False)

    bac_si = relationship('NguoiDung')
    chi_tiet = relationship('ChiTietDonThuoc', backref='phieu_kham', lazy=True, cascade='all, delete-orphan')
    hoa_don = relationship('HoaDon', backref='phieu_kham', uselist=False)


class ChiTietDonThuoc(db.Model):
    __tablename__ = 'chi_tiet_don_thuoc'
    __table_args__ = (CheckConstraint('so_luong > 0'),)

    phieu_kham_id = Column(Integer, ForeignKey(PhieuKham.id), primary_key=True)
    thuoc_id = Column(Integer, ForeignKey(Thuoc.id), primary_key=True)
    so_luong = Column(Integer, nullable=False)
    cach_dung = Column(String(255), nullable=False)
    don_gia = Column(Numeric(12, 0), nullable=False)

    thuoc = relationship('Thuoc')

    @property
    def thanh_tien(self):
        return self.so_luong * self.don_gia


class HoaDon(BaseModel):
    __tablename__ = 'hoa_don'

    phieu_kham_id = Column(Integer, ForeignKey(PhieuKham.id), nullable=False, unique=True)
    thu_ngan_id = Column(Integer, ForeignKey(NguoiDung.id), nullable=False)
    ngay_thanh_toan = Column(DateTime, nullable=False, default=datetime.now)
    tien_kham = Column(Numeric(12, 0), nullable=False)
    tien_thuoc = Column(Numeric(12, 0), nullable=False, default=0)
    tong_tien = Column(Numeric(12, 0), nullable=False)

    thu_ngan = relationship('NguoiDung')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if not VaiTro.query.first():
            from werkzeug.security import generate_password_hash

            vt = {ma: VaiTro(ma=ma, ten=ten) for ma, ten in [
                (VaiTro.Y_TA, 'Y tá'), (VaiTro.BAC_SI, 'Bác sĩ'),
                (VaiTro.THU_NGAN, 'Thu ngân'), (VaiTro.QUAN_TRI, 'Quản trị viên')]}
            db.session.add_all(vt.values())

            db.session.add_all([
                QuyDinh(ma='SO_BN_TOI_DA', ten='Số bệnh nhân khám tối đa mỗi ngày', gia_tri='40'),
                QuyDinh(ma='TIEN_KHAM', ten='Tiền khám (VNĐ)', gia_tri='100000'),
            ])

            for ho_ten, username, ma in [('Quản trị viên', 'admin', VaiTro.QUAN_TRI),
                                         ('Nguyễn Thị Y Tá', 'yta', VaiTro.Y_TA),
                                         ('Trần Văn Bác Sĩ', 'bacsi', VaiTro.BAC_SI),
                                         ('Lê Thị Thu Ngân', 'thungan', VaiTro.THU_NGAN)]:
                db.session.add(NguoiDung(ho_ten=ho_ten, username=username, vai_tro=vt[ma],
                                         password=generate_password_hash('123456')))

            dv = {ten: DonVi(ten=ten) for ten in ['Viên', 'Chai', 'Vỉ']}
            db.session.add_all(dv.values())

            thuoc = [('Paracetamol 500mg', 1000, 'Viên'), ('Efferalgan 500mg', 3000, 'Viên'),
                     ('Panadol Extra', 15000, 'Vỉ'), ('Ibuprofen 400mg', 1200, 'Viên'),
                     ('Amoxicillin 500mg', 1500, 'Viên'), ('Cefuroxime 500mg', 6000, 'Viên'),
                     ('Azithromycin 250mg', 5000, 'Viên'), ('Metronidazole 250mg', 700, 'Viên'),
                     ('Cetirizine 10mg', 800, 'Viên'), ('Loratadine 10mg', 1000, 'Viên'),
                     ('Omeprazole 20mg', 2000, 'Viên'), ('Domperidone 10mg', 700, 'Viên'),
                     ('Loperamide 2mg', 600, 'Viên'), ('Berberin 100mg', 5000, 'Vỉ'),
                     ('Dexamethasone 0.5mg', 300, 'Viên'), ('Prednisolone 5mg', 500, 'Viên'),
                     ('Salbutamol 2mg', 400, 'Viên'), ('Ambroxol 30mg', 800, 'Viên'),
                     ('Acetylcysteine 200mg', 1500, 'Viên'), ('Alpha Choay 4.2mg', 20000, 'Vỉ'),
                     ('Vitamin C 500mg', 500, 'Viên'), ('Vitamin 3B', 12000, 'Vỉ'),
                     ('Canxi D3', 25000, 'Vỉ'), ('Amlodipine 5mg', 1000, 'Viên'),
                     ('Metformin 500mg', 800, 'Viên'), ('Siro ho Prospan 100ml', 85000, 'Chai'),
                     ('Siro Bổ phế 125ml', 35000, 'Chai'), ('Nước muối sinh lý 0.9% 500ml', 5000, 'Chai'),
                     ('Thuốc nhỏ mắt V.Rohto 13ml', 55000, 'Chai'), ('Povidone iodine 10% 20ml', 25000, 'Chai')]
            for ten, gia, ten_dv in thuoc:
                db.session.add(Thuoc(ten=ten, don_gia=gia, don_vi=dv[ten_dv]))

            db.session.commit()
            print('Đã tạo dữ liệu ban đầu.')
        else:
            print('CSDL đã có dữ liệu, bỏ qua bước tạo dữ liệu.')
