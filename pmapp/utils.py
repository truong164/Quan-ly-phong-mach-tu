import os
import unicodedata
from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def yeu_cau_vai_tro(*ma_vai_tro):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.la(*ma_vai_tro):
                abort(403)
            return f(*args, **kwargs)
        return login_required(wrapper)
    return decorator


def dinh_dang_tien(so):
    if so is None:
        return ''
    return '{:,.0f}'.format(so).replace(',', '.')


def bo_dau(chuoi):
    chuoi = chuoi.replace('đ', 'd').replace('Đ', 'D')
    return ''.join(c for c in unicodedata.normalize('NFD', chuoi) if unicodedata.category(c) != 'Mn')


def chuan_hoa_sdt(sdt):
    sdt = sdt.strip()
    return '+84' + sdt[1:] if sdt.startswith('0') else sdt


def gui_sms(sdt, noi_dung):
    sid = os.environ.get('TWILIO_ACCOUNT_SID')
    token = os.environ.get('TWILIO_AUTH_TOKEN')
    so_gui = os.environ.get('TWILIO_FROM')

    if sid and token and so_gui:
        try:
            from twilio.rest import Client

            Client(sid, token).messages.create(to=chuan_hoa_sdt(sdt), from_=so_gui, body=noi_dung)
            return True
        except Exception as ex:  # sai so, het tien, mat mang...
            print(f'[SMS] Gửi tới {sdt} thất bại: {ex}')
            return False

    print(f'[SMS giả lập] -> {sdt}: {noi_dung}')
    return True
