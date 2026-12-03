from datetime import date, datetime

from flask import flash, jsonify, redirect, render_template, request
from flask_login import current_user, login_user, logout_user

from pmapp import app, dao, login, utils
from pmapp.models import LichKham, VaiTro

TRANG_CHU_VAI_TRO = {
    VaiTro.QUAN_TRI: '/admin',
    VaiTro.Y_TA: '/danh-sach-kham',
    VaiTro.BAC_SI: '/kham-benh',
    VaiTro.THU_NGAN: '/thanh-toan',
}


def trang_chu(u):
    return TRANG_CHU_VAI_TRO.get(u.vai_tro.ma, '/') if u.vai_tro else '/'


def doc_ngay(chuoi, mac_dinh=None):
    try:
        return datetime.strptime(chuoi, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        return mac_dinh



@app.route('/login')
def login_view():
    if current_user.is_authenticated:
        return redirect(trang_chu(current_user))
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username', '')
    password = request.form.get('password', '')

    u = dao.authorize(username=username, password=password)
    if not u:
        return render_template('login.html', err_msg='Sai tên đăng nhập hoặc mật khẩu!')

    login_user(user=u)

    next = request.args.get('next')
    if next and next.startswith('/') and not next.startswith('//'):
        return redirect(next)
    return redirect(trang_chu(u))


@app.route('/logout')
def logout_view():
    logout_user()
    return redirect('/login')



@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(trang_chu(current_user))
    return render_template('index.html', f={}, hom_nay=date.today())


@app.route('/dang-ky', methods=['post'])
def dang_ky_online():
    f = request.form
    ngay_kham = doc_ngay(f.get('ngay_kham'))
    lk, err = dao.dang_ky_kham(ho_ten=f.get('ho_ten'), gioi_tinh=f.get('gioi_tinh'), nam_sinh=f.get('nam_sinh'),
                               dia_chi=f.get('dia_chi'), sdt=f.get('so_dien_thoai'),
                               ngay_kham=ngay_kham, hinh_thuc=LichKham.ONLINE)
    if err:
        return render_template('index.html', f=f, hom_nay=date.today(), err_msg=err)

    flash(f'Đăng ký khám thành công! Hẹn {lk.benh_nhan.ho_ten} ngày {lk.ngay_kham:%d/%m/%Y}. '
          f'Phòng khám sẽ nhắn tin xác nhận số thứ tự qua số {lk.benh_nhan.so_dien_thoai}.', 'success')
    return redirect('/')


@app.route('/api/so-cho')
def api_so_cho():
    ngay = doc_ngay(request.args.get('ngay'))
    if ngay is None:
        return jsonify({'error': 'Ngày không hợp lệ'}), 400
    dsk = dao.tim_danh_sach_theo_ngay(ngay)
    return jsonify({
        'con_lai': dao.so_cho_con_lai(ngay),
        'toi_da': dao.so_bn_toi_da(),
        'da_chot': bool(dsk and dsk.da_hoan_tat),
    })



def render_danh_sach(ngay, f=None, err_msg=None):
    return render_template('danh_sach_kham.html', ngay=ngay, f=f or {}, err_msg=err_msg,
                           dsk=dao.tim_danh_sach_theo_ngay(ngay),
                           ds=dao.lay_lich_kham_theo_ngay(ngay),
                           con_lai=dao.so_cho_con_lai(ngay), toi_da=dao.so_bn_toi_da())


@app.route('/danh-sach-kham')
@utils.yeu_cau_vai_tro(VaiTro.Y_TA)
def danh_sach_kham():
    return render_danh_sach(doc_ngay(request.args.get('ngay'), date.today()))


@app.route('/danh-sach-kham', methods=['post'])
@utils.yeu_cau_vai_tro(VaiTro.Y_TA)
def them_benh_nhan_tai_quay():
    f = request.form
    ngay = doc_ngay(f.get('ngay'), date.today())
    lk, err = dao.dang_ky_kham(ho_ten=f.get('ho_ten'), gioi_tinh=f.get('gioi_tinh'), nam_sinh=f.get('nam_sinh'),
                               dia_chi=f.get('dia_chi'), sdt=f.get('so_dien_thoai'),
                               ngay_kham=ngay, hinh_thuc=LichKham.TAI_QUAY, y_ta=current_user)
    if err:
        return render_danh_sach(ngay, f=f, err_msg=err)

    flash(f'Đã thêm {lk.benh_nhan.ho_ten} vào danh sách.', 'success')
    return redirect(f'/danh-sach-kham?ngay={ngay.isoformat()}')


@app.route('/danh-sach-kham/hoan-tat', methods=['post'])
@utils.yeu_cau_vai_tro(VaiTro.Y_TA)
def hoan_tat_danh_sach():
    ngay = doc_ngay(request.form.get('ngay'), date.today())
    ket_qua, err = dao.hoan_tat_danh_sach(ngay, current_user)
    if err:
        flash(err, 'error')
    else:
        thanh_cong, loi = ket_qua
        flash(f'Đã hoàn tất danh sách ngày {ngay:%d/%m/%Y}. Gửi SMS thành công {thanh_cong} tin'
              + (f', lỗi {loi} tin (bấm "Gửi lại SMS").' if loi else '.'), 'warning' if loi else 'success')
    return redirect(f'/danh-sach-kham?ngay={ngay.isoformat()}')


@app.route('/danh-sach-kham/gui-lai-sms', methods=['post'])
@utils.yeu_cau_vai_tro(VaiTro.Y_TA)
def gui_lai_sms():
    ngay = doc_ngay(request.form.get('ngay'), date.today())
    dsk = dao.tim_danh_sach_theo_ngay(ngay)
    if not dsk or not dsk.da_hoan_tat:
        flash('Danh sách chưa hoàn tất nên chưa gửi SMS.', 'error')
    else:
        thanh_cong, loi = dao.gui_sms_danh_sach(ngay, chi_tin_chua_gui=True)
        if thanh_cong + loi == 0:
            flash('Tất cả bệnh nhân đã nhận SMS.', 'info')
        else:
            flash(f'Gửi lại SMS: thành công {thanh_cong}, lỗi {loi}.', 'warning' if loi else 'success')
    return redirect(f'/danh-sach-kham?ngay={ngay.isoformat()}')


@app.route('/api/benh-nhan')
@utils.yeu_cau_vai_tro(VaiTro.Y_TA)
def api_tim_benh_nhan():
    """Nut 'Tim' o MH03: tim benh nhan cu theo so dien thoai de dien san thong tin."""
    bn = dao.tim_benh_nhan_theo_sdt(request.args.get('sdt'))
    if not bn:
        return jsonify({}), 404
    return jsonify({'ho_ten': bn.ho_ten, 'gioi_tinh': bn.gioi_tinh, 'nam_sinh': bn.nam_sinh,
                    'dia_chi': bn.dia_chi or ''})



def render_kham_benh(ngay, lk=None, f=None, don=None, err_msg=None):
    return render_template('kham_benh.html', ngay=ngay, hom_nay=date.today(), lk=lk, f=f or {}, don=don or [],
                           err_msg=err_msg, cho_kham=dao.tim_cho_kham(ngay), thuoc=dao.load_thuoc(),
                           lich_su=dao.lich_su_kham(lk.benh_nhan_id) if lk else [])


@app.route('/kham-benh')
@utils.yeu_cau_vai_tro(VaiTro.BAC_SI)
def kham_benh():
    ngay = doc_ngay(request.args.get('ngay'), date.today())
    lk = dao.get_lich_kham(request.args.get('lk')) if request.args.get('lk') else None
    if lk and lk.trang_thai != LichKham.TRONG_DANH_SACH:
        flash('Bệnh nhân này không ở trạng thái chờ khám.', 'error')
        return redirect(f'/kham-benh?ngay={ngay.isoformat()}')
    if lk:
        ngay = lk.ngay_kham
    return render_kham_benh(ngay, lk)


@app.route('/kham-benh', methods=['post'])
@utils.yeu_cau_vai_tro(VaiTro.BAC_SI)
def luu_phieu_kham():
    f = request.form
    ngay = doc_ngay(f.get('ngay'), date.today())
    lk = dao.get_lich_kham(f.get('lich_kham_id'))
    don, err = dao.doc_don_thuoc(f.getlist('thuoc_id'), f.getlist('so_luong'), f.getlist('cach_dung'))
    if not err:
        pk, err = dao.luu_phieu_kham(lk, current_user, f.get('trieu_chung'), f.get('du_doan_benh'), don)
    if err:
        if lk is None or lk.trang_thai != LichKham.TRONG_DANH_SACH:
            flash(err, 'error')
            return redirect(f'/kham-benh?ngay={ngay.isoformat()}')
        return render_kham_benh(lk.ngay_kham, lk, f=f, don=don, err_msg=err)

    flash(f'Đã lưu phiếu khám của {lk.benh_nhan.ho_ten}.', 'success')
    return redirect(f'/kham-benh?ngay={lk.ngay_kham.isoformat()}')



@app.route('/thanh-toan')
@utils.yeu_cau_vai_tro(VaiTro.THU_NGAN)
def thanh_toan():
    kw = request.args.get('kw', '')
    pk = dao.get_phieu_kham(request.args.get('pk')) if request.args.get('pk') else None
    tien = dao.tinh_tien(pk) if pk else None
    return render_template('thanh_toan.html', kw=kw, pk=pk, tien=tien,
                           cho_thanh_toan=dao.tim_chua_thanh_toan(kw))


@app.route('/thanh-toan', methods=['post'])
@utils.yeu_cau_vai_tro(VaiTro.THU_NGAN)
def xac_nhan_thanh_toan():
    pk = dao.get_phieu_kham(request.form.get('phieu_kham_id'))
    hd, err = dao.thanh_toan(pk, current_user)
    if err:
        flash(err, 'error')
    else:
        flash(f'Đã thanh toán {utils.dinh_dang_tien(hd.tong_tien)} đ. Bấm "In hóa đơn" để in.', 'success')
    return redirect(f'/thanh-toan?pk={pk.id}' if pk else '/thanh-toan')


# ---------------------------------------------------------------------------

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


@app.template_filter('tien')
def tien(so):
    return utils.dinh_dang_tien(so)


@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from pmapp import admin  # noqa: F401  dang ky trang /admin
        app.run(debug=True)
