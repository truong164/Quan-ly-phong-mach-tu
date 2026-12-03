
import re
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import extract, func, or_
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash

from pmapp import db, utils
from pmapp.models import (BenhNhan, ChiTietDonThuoc, DanhSachKham, DonVi, HoaDon, LichKham, NguoiDung,
                          PhieuKham, QuyDinh, Thuoc)




def authorize(username, password):
    u = NguoiDung.query.filter(NguoiDung.username.__eq__(username.strip())).first()
    if u and u.active and check_password_hash(u.password, password.strip()):
        return u
    return None


def get_user_by_id(id):
    return db.session.get(NguoiDung, int(id))




def lay_quy_dinh(ma, mac_dinh=None):
    qd = QuyDinh.query.filter(QuyDinh.ma.__eq__(ma)).first()
    return qd.gia_tri if qd else mac_dinh


def lay_quy_dinh_so(ma, mac_dinh=0):
    try:
        return int(lay_quy_dinh(ma, mac_dinh))
    except (TypeError, ValueError):
        return mac_dinh


def so_bn_toi_da():
    return lay_quy_dinh_so('SO_BN_TOI_DA', 40)


def tien_kham():
    return Decimal(lay_quy_dinh_so('TIEN_KHAM', 100000))


def load_thuoc(kw=None):
    query = Thuoc.query
    if kw:
        query = query.filter(Thuoc.ten.contains(kw))
    return query.order_by(Thuoc.ten).all()


def count_thuoc_by_don_vi():
    return (db.session.query(DonVi.id, DonVi.ten, func.count(Thuoc.id))
            .join(Thuoc, Thuoc.don_vi_id == DonVi.id, isouter=True)
            .group_by(DonVi.id, DonVi.ten).all())


def tim_benh_nhan_theo_sdt(sdt):
    """BenhNhan.timTheoSDT()"""
    return BenhNhan.query.filter(BenhNhan.so_dien_thoai.__eq__((sdt or '').strip())).first()


def kiem_tra_benh_nhan(ho_ten, gioi_tinh, nam_sinh, sdt):
    """Tra ve thong bao loi, hoac None neu du lieu hop le."""
    if not ho_ten or not ho_ten.strip():
        return 'Vui lòng nhập họ tên.'
    if len(ho_ten.strip()) > 100:
        return 'Họ tên tối đa 100 ký tự.'
    if gioi_tinh not in BenhNhan.GIOI_TINH:
        return 'Vui lòng chọn giới tính.'
    try:
        nam_sinh = int(nam_sinh)
    except (TypeError, ValueError):
        return 'Năm sinh phải là số.'
    if not 1900 <= nam_sinh <= date.today().year:
        return f'Năm sinh phải từ 1900 đến {date.today().year}.'
    if not re.fullmatch(r'0\d{9}', (sdt or '').strip()):
        return 'Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0.'
    return None


def luu_benh_nhan(ho_ten, gioi_tinh, nam_sinh, dia_chi, sdt, cap_nhat=False):
    bn = tim_benh_nhan_theo_sdt(sdt)
    if bn is None:
        bn = BenhNhan(ho_ten=ho_ten.strip(), gioi_tinh=gioi_tinh, nam_sinh=int(nam_sinh),
                      dia_chi=(dia_chi or '').strip(), so_dien_thoai=sdt.strip())
        db.session.add(bn)
    elif cap_nhat:
        bn.ho_ten = ho_ten.strip()
        bn.gioi_tinh = gioi_tinh
        bn.nam_sinh = int(nam_sinh)
        bn.dia_chi = (dia_chi or '').strip()
    return bn


def dem_lich_kham(ngay):
    return LichKham.query.filter(LichKham.ngay_kham == ngay,
                                 LichKham.trang_thai != LichKham.DA_HUY).count()


def so_cho_con_lai(ngay):
    """DanhSachKham.soChoConLai() - QD1: toi da SO_BN_TOI_DA benh nhan moi ngay"""
    return max(so_bn_toi_da() - dem_lich_kham(ngay), 0)


def tim_danh_sach_theo_ngay(ngay):
    """DanhSachKham.timTheoNgay()"""
    return DanhSachKham.query.filter(DanhSachKham.ngay_kham == ngay).first()


def lay_lich_kham_theo_ngay(ngay):
    """Tat ca benh nhan cua 1 ngay (online + tai quay), theo thu tu dang ky."""
    return (LichKham.query.filter(LichKham.ngay_kham == ngay, LichKham.trang_thai != LichKham.DA_HUY)
            .order_by(LichKham.id).all())


def dang_ky_kham(ho_ten, gioi_tinh, nam_sinh, dia_chi, sdt, ngay_kham, hinh_thuc, y_ta=None):
    sdt = (sdt or '').strip()
    err = kiem_tra_benh_nhan(ho_ten, gioi_tinh, nam_sinh, sdt)
    if err:
        return None, err

    if ngay_kham is None:
        return None, 'Vui lòng chọn ngày khám.'
    if ngay_kham < date.today():
        return None, 'Ngày khám không được ở quá khứ.'

    ngay_str = ngay_kham.strftime('%d/%m/%Y')
    dsk = tim_danh_sach_theo_ngay(ngay_kham)
    if dsk and dsk.da_hoan_tat:
        return None, f'Danh sách khám ngày {ngay_str} đã chốt, vui lòng chọn ngày khác.'

    if so_cho_con_lai(ngay_kham) <= 0:
        return None, f'Ngày {ngay_str} đã đủ {so_bn_toi_da()} bệnh nhân, vui lòng chọn ngày khác.'

    bn_cu = tim_benh_nhan_theo_sdt(sdt)
    if bn_cu and LichKham.query.filter(LichKham.benh_nhan_id == bn_cu.id,
                                       LichKham.ngay_kham == ngay_kham).first():
        return None, f'Số điện thoại {sdt} đã đăng ký khám ngày {ngay_str}.'

    bn = luu_benh_nhan(ho_ten, gioi_tinh, nam_sinh, dia_chi, sdt, cap_nhat=(hinh_thuc == LichKham.TAI_QUAY))
    lk = LichKham(benh_nhan=bn, ngay_kham=ngay_kham, hinh_thuc=hinh_thuc, trang_thai=LichKham.DA_DANG_KY)

    if hinh_thuc == LichKham.TAI_QUAY:
        if dsk is None:
            dsk = DanhSachKham(ngay_kham=ngay_kham, y_ta=y_ta, trang_thai=DanhSachKham.DANG_LAP)
            db.session.add(dsk)
        lk.danh_sach_kham = dsk
        lk.trang_thai = LichKham.TRONG_DANH_SACH

    db.session.add(lk)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, 'Không lưu được lịch khám (dữ liệu bị trùng), vui lòng thử lại.'
    return lk, None


def gui_sms_danh_sach(ngay, chi_tin_chua_gui=False):
    thanh_cong = loi = 0
    for stt, lk in enumerate(lay_lich_kham_theo_ngay(ngay), start=1):
        if chi_tin_chua_gui and lk.da_gui_sms:
            continue
        noi_dung = (f'Phong mach tu: {utils.bo_dau(lk.benh_nhan.ho_ten)} co lich kham ngay '
                    f'{ngay:%d/%m/%Y}, so thu tu {stt}. Vui long den dung gio. Hotline 0909000000')
        if utils.gui_sms(lk.benh_nhan.so_dien_thoai, noi_dung):
            lk.da_gui_sms = True
            thanh_cong += 1
        else:
            loi += 1
    db.session.commit()
    return thanh_cong, loi


def hoan_tat_danh_sach(ngay, y_ta):
    ds = lay_lich_kham_theo_ngay(ngay)
    if not ds:
        return None, 'Chưa có bệnh nhân nào để lập danh sách.'

    dsk = tim_danh_sach_theo_ngay(ngay)
    if dsk and dsk.da_hoan_tat:
        return None, 'Danh sách ngày này đã hoàn tất trước đó.'
    if dsk is None:
        dsk = DanhSachKham(ngay_kham=ngay, y_ta=y_ta, trang_thai=DanhSachKham.DANG_LAP)
        db.session.add(dsk)

    for lk in ds:
        if lk.trang_thai == LichKham.DA_DANG_KY:
            lk.danh_sach_kham = dsk
            lk.trang_thai = LichKham.TRONG_DANH_SACH
    dsk.trang_thai = DanhSachKham.DA_HOAN_TAT
    db.session.commit()

    return gui_sms_danh_sach(ngay), None


def tim_cho_kham(ngay):
    return (LichKham.query.filter(LichKham.ngay_kham == ngay,
                                  LichKham.trang_thai == LichKham.TRONG_DANH_SACH)
            .order_by(LichKham.id).all())


def get_lich_kham(id):
    try:
        return db.session.get(LichKham, int(id))
    except (TypeError, ValueError):
        return None


def lich_su_kham(benh_nhan_id):
    return (PhieuKham.query.join(LichKham, PhieuKham.lich_kham_id == LichKham.id)
            .filter(LichKham.benh_nhan_id == benh_nhan_id)
            .order_by(PhieuKham.ngay_kham.desc(), PhieuKham.id.desc()).all())


def doc_don_thuoc(thuoc_ids, so_luongs, cach_dungs):
    don, da_co = [], set()
    for thuoc_id, so_luong, cach_dung in zip(thuoc_ids, so_luongs, cach_dungs):
        try:
            thuoc = db.session.get(Thuoc, int(thuoc_id))
        except (TypeError, ValueError):
            thuoc = None
        if thuoc is None:
            return don, 'Có thuốc không tồn tại trong danh mục.'
        try:
            so_luong = int(so_luong)
        except (TypeError, ValueError):
            so_luong = 0
        dong = {'thuoc': thuoc, 'so_luong': so_luong, 'cach_dung': (cach_dung or '').strip()}
        don.append(dong)
        if thuoc.id in da_co:
            return don, f'Thuốc "{thuoc.ten}" bị kê 2 lần, vui lòng gộp lại.'
        da_co.add(thuoc.id)
        if not 1 <= so_luong <= 1000:
            return don, f'Số lượng thuốc "{thuoc.ten}" phải từ 1 đến 1000.'
        if not dong['cach_dung']:
            return don, f'Vui lòng nhập cách dùng cho thuốc "{thuoc.ten}".'
    return don, None


def luu_phieu_kham(lich_kham, bac_si, trieu_chung, du_doan_benh, don):
    if lich_kham is None or lich_kham.trang_thai != LichKham.TRONG_DANH_SACH:
        return None, 'Bệnh nhân này không ở trạng thái chờ khám.'

    trieu_chung = (trieu_chung or '').strip()
    du_doan_benh = (du_doan_benh or '').strip()
    if not trieu_chung or not du_doan_benh:
        return None, 'Vui lòng nhập triệu chứng và dự đoán bệnh.'
    if len(du_doan_benh) > 255:
        return None, 'Dự đoán bệnh tối đa 255 ký tự.'

    pk = PhieuKham(lich_kham=lich_kham, bac_si=bac_si, ngay_kham=lich_kham.ngay_kham,
                   trieu_chung=trieu_chung, du_doan_benh=du_doan_benh)
    for dong in don:
        pk.chi_tiet.append(ChiTietDonThuoc(thuoc=dong['thuoc'], so_luong=dong['so_luong'],
                                           cach_dung=dong['cach_dung'], don_gia=dong['thuoc'].don_gia))

    lich_kham.trang_thai = LichKham.DA_KHAM
    db.session.add(pk)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, 'Bệnh nhân này đã có phiếu khám.'
    return pk, None



def tim_chua_thanh_toan(kw=None):
    query = (PhieuKham.query.join(LichKham, PhieuKham.lich_kham_id == LichKham.id)
             .join(BenhNhan, LichKham.benh_nhan_id == BenhNhan.id)
             .filter(LichKham.trang_thai == LichKham.DA_KHAM))
    if kw:
        kw = kw.strip()
        query = query.filter(or_(BenhNhan.ho_ten.contains(kw), BenhNhan.so_dien_thoai.contains(kw)))
    return query.order_by(PhieuKham.ngay_kham, PhieuKham.id).all()


def get_phieu_kham(id):
    try:
        return db.session.get(PhieuKham, int(id))
    except (TypeError, ValueError):
        return None


def tinh_tien(phieu_kham):
    if phieu_kham.hoa_don:
        hd = phieu_kham.hoa_don
        return hd.tien_kham, hd.tien_thuoc, hd.tong_tien

    tk = tien_kham()
    tt = sum((ct.thanh_tien for ct in phieu_kham.chi_tiet), Decimal(0))
    return tk, tt, tk + tt


def thanh_toan(phieu_kham, thu_ngan):
    if phieu_kham is None:
        return None, 'Không tìm thấy phiếu khám.'
    if phieu_kham.hoa_don or phieu_kham.lich_kham.trang_thai == LichKham.DA_THANH_TOAN:
        return None, 'Phiếu khám này đã được thanh toán.'

    tk, tt, tong = tinh_tien(phieu_kham)
    hd = HoaDon(phieu_kham=phieu_kham, thu_ngan=thu_ngan, ngay_thanh_toan=datetime.now(),
                tien_kham=tk, tien_thuoc=tt, tong_tien=tong)
    phieu_kham.lich_kham.trang_thai = LichKham.DA_THANH_TOAN
    db.session.add(hd)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, 'Phiếu khám này đã được thanh toán.'
    return hd, None



def thong_ke_doanh_thu(thang, nam):
    ngay = func.date(HoaDon.ngay_thanh_toan)
    rows = (db.session.query(ngay, func.count(HoaDon.id), func.sum(HoaDon.tong_tien))
            .filter(extract('month', HoaDon.ngay_thanh_toan) == thang,
                    extract('year', HoaDon.ngay_thanh_toan) == nam)
            .group_by(ngay).order_by(ngay).all())

    tong = sum((r[2] for r in rows), Decimal(0))
    ket_qua = []
    for r in rows:
        ket_qua.append({
            'ngay': r[0],
            'so_benh_nhan': r[1],
            'doanh_thu': r[2],
            'ty_le': round(float(r[2]) * 100 / float(tong), 1) if tong else 0,  # tinhTyLe()
        })
    return ket_qua, tong


def thong_ke_thuoc(thang, nam):
    so_lan = func.count(ChiTietDonThuoc.phieu_kham_id)
    return (db.session.query(Thuoc.ten, DonVi.ten, func.sum(ChiTietDonThuoc.so_luong), so_lan)
            .select_from(Thuoc)
            .join(ChiTietDonThuoc, ChiTietDonThuoc.thuoc_id == Thuoc.id)
            .join(DonVi, Thuoc.don_vi_id == DonVi.id)
            .join(PhieuKham, ChiTietDonThuoc.phieu_kham_id == PhieuKham.id)
            .filter(extract('month', PhieuKham.ngay_kham) == thang,
                    extract('year', PhieuKham.ngay_kham) == nam)
            .group_by(Thuoc.id, Thuoc.ten, DonVi.ten)
            .order_by(so_lan.desc(), Thuoc.ten).all())
