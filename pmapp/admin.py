
from datetime import date

from flask import flash, redirect, request, url_for
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin import babel as admin_babel
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user, logout_user
from wtforms.validators import NumberRange, ValidationError

from pmapp import app, dao, db, utils
from pmapp.models import ChiTietDonThuoc, DonVi, QuyDinh, Thuoc, VaiTro



VIET_HOA = {
    'List': 'Danh sách', 'Create': 'Thêm mới', 'Edit': 'Sửa', 'Details': 'Chi tiết',
    'Add Filter': 'Bộ lọc', 'Search': 'Tìm kiếm', 'Apply': 'Áp dụng', 'Reset Filters': 'Xóa bộ lọc',
    'Save': 'Lưu', 'Save and Add Another': 'Lưu và thêm tiếp', 'Save and Continue Editing': 'Lưu và sửa tiếp',
    'Cancel': 'Hủy', 'Delete': 'Xóa', 'Delete record': 'Xóa', 'Edit Record': 'Sửa', 'View Record': 'Xem',
    'Are you sure you want to delete this record?': 'Bạn chắc chắn muốn xóa?',
    'Are you sure you want to delete selected records?': 'Bạn chắc chắn muốn xóa các dòng đã chọn?',
    'There are no items in the table.': 'Chưa có dữ liệu.',
    'Record was successfully created.': 'Đã thêm thành công.',
    'Record was successfully saved.': 'Đã lưu thành công.',
    'Record was successfully deleted.': 'Đã xóa thành công.',
    'With selected': 'Với các dòng đã chọn', 'Select page size': 'Số dòng mỗi trang',
    'Home': 'Trang chủ', 'Add': 'Thêm', 'Remove': 'Bỏ',
}
_gettext_goc = admin_babel.gettext


def gettext_viet(string, **variables):
    return _gettext_goc(VIET_HOA.get(string, string), **variables)


admin_babel.gettext = gettext_viet


def la_quan_tri():
    return current_user.is_authenticated and current_user.la(VaiTro.QUAN_TRI)


class MyAdminIndexView(AdminIndexView):
    """Mockup khong co trang Home: quan tri vien vao thang trang Thong ke (MH06)."""

    @expose('/')
    def index(self):
        if la_quan_tri():
            return redirect(url_for('thongke.index'))
        return self.render('admin/index.html')

    def is_visible(self):
        return False  # an muc "Home" tren menu


admin = Admin(app=app, name='Quản trị phòng mạch tư', index_view=MyAdminIndexView())


class AuthenticatedView(ModelView):
    def is_accessible(self) -> bool:
        return la_quan_tri()


class BaseAuthenticatedView(BaseView):
    def is_accessible(self) -> bool:
        return la_quan_tri()



GIOI_HAN_QUY_DINH = {
    'SO_BN_TOI_DA': (1, 500),
    'TIEN_KHAM': (0, 100_000_000),
}


class QuyDinhView(AuthenticatedView):
    can_create = False
    can_delete = False
    column_list = ['ten', 'gia_tri']
    column_labels = {'ten': 'Quy định', 'gia_tri': 'Giá trị'}
    column_editable_list = ['gia_tri']
    form_columns = ['gia_tri']

    def on_model_change(self, form, model, is_created):
        nho, lon = GIOI_HAN_QUY_DINH.get(model.ma, (0, 10 ** 9))
        try:
            gia_tri = int(str(model.gia_tri).strip())
        except ValueError:
            raise ValidationError(f'{model.ten}: phải là số nguyên.')
        if not nho <= gia_tri <= lon:
            raise ValidationError(f'{model.ten}: phải từ {nho} đến {lon}.')
        model.gia_tri = str(gia_tri)


class ThuocView(AuthenticatedView):
    column_list = ['ten', 'don_vi', 'don_gia']
    column_labels = {'ten': 'Tên thuốc', 'don_vi': 'Đơn vị', 'don_gia': 'Đơn giá (VNĐ)'}
    column_searchable_list = ['ten']
    column_filters = ['ten', 'don_gia']
    column_sortable_list = ['ten', 'don_gia']
    form_columns = ['ten', 'don_vi', 'don_gia']
    form_args = {'don_gia': {'validators': [NumberRange(min=0, message='Đơn giá không được âm')]}}
    column_formatters = {'don_gia': lambda v, c, m, p: utils.dinh_dang_tien(m.don_gia)}
    page_size = 6  # giong mockup MH07: 6 thuoc / trang
    can_set_page_size = True

    def delete_model(self, model):
        # Thuoc da co trong don thuoc thi khong xoa, de giu dung lich su don thuoc
        if ChiTietDonThuoc.query.filter(ChiTietDonThuoc.thuoc_id.__eq__(model.id)).first():
            flash(f'Thuốc "{model.ten}" đã có trong đơn thuốc, không thể xoá.', 'error')
            return False
        return super().delete_model(model)


class DonViView(AuthenticatedView):
    column_list = ['ten', 'thuoc']
    column_labels = {'ten': 'Tên đơn vị', 'thuoc': 'Số thuốc'}
    column_searchable_list = ['ten']
    column_formatters = {'thuoc': lambda v, c, m, p: len(m.thuoc)}
    form_columns = ['ten']

    def delete_model(self, model):
        if model.thuoc:
            flash(f'Đơn vị "{model.ten}" đang được {len(model.thuoc)} thuốc sử dụng, không thể xoá.', 'error')
            return False
        return super().delete_model(model)


class StatsView(BaseAuthenticatedView):


    @expose('/')
    def index(self):
        hom_nay = date.today()
        try:
            thang = int(request.args.get('thang', hom_nay.month))
            nam = int(request.args.get('nam', hom_nay.year))
        except ValueError:
            thang, nam = hom_nay.month, hom_nay.year
        if not 1 <= thang <= 12:
            thang = hom_nay.month

        doanh_thu, tong = dao.thong_ke_doanh_thu(thang, nam)
        return self.render('admin/thong_ke.html', thang=thang, nam=nam,
                           doanh_thu=doanh_thu, tong=tong, thuoc=dao.thong_ke_thuoc(thang, nam))


class LogoutView(BaseView):
    @expose('/')
    def index(self):
        logout_user()
        return redirect('/login')

    def is_accessible(self) -> bool:
        return current_user.is_authenticated


admin.add_view(QuyDinhView(QuyDinh, db.session, name='Quy định'))
admin.add_view(ThuocView(Thuoc, db.session, name='Thuốc'))
admin.add_view(DonViView(DonVi, db.session, name='Đơn vị thuốc'))
admin.add_view(StatsView(name='Thống kê', endpoint='thongke', url='thong-ke'))
admin.add_view(LogoutView(name='Đăng xuất'))
