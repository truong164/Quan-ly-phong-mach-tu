from urllib.parse import quote

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

MAT_KHAU_MYSQL = 'root'

app = Flask(__name__)
app.secret_key = 'PhongMach@2026#doi-chuoi-nay-thanh-chuoi-bat-ky'
app.config["SQLALCHEMY_DATABASE_URI"] = ("mysql+pymysql://root:%s@localhost/phongmach?charset=utf8mb4"
                                         % quote(MAT_KHAU_MYSQL))
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'
login.login_message = 'Vui lòng đăng nhập để tiếp tục.'
