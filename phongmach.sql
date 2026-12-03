

DROP DATABASE IF EXISTS phongmach;
CREATE DATABASE phongmach CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE phongmach;


CREATE TABLE vai_tro (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    ma   VARCHAR(20) NOT NULL UNIQUE,
    ten  VARCHAR(50) NOT NULL
);


CREATE TABLE quy_dinh (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    ma      VARCHAR(50)  NOT NULL UNIQUE,
    ten     VARCHAR(255) NOT NULL,
    gia_tri VARCHAR(50)  NOT NULL
);


CREATE TABLE don_vi (
    id  INT AUTO_INCREMENT PRIMARY KEY,
    ten VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE thuoc (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    ten       VARCHAR(100)   NOT NULL UNIQUE,
    don_gia   DECIMAL(12, 0) NOT NULL CHECK (don_gia >= 0),
    don_vi_id INT            NOT NULL,
    CONSTRAINT fk_thuoc_don_vi FOREIGN KEY (don_vi_id) REFERENCES don_vi (id)
);



CREATE TABLE nguoi_dung (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten     VARCHAR(100) NOT NULL,
    username   VARCHAR(50)  NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    vai_tro_id INT          NOT NULL,
    active     BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT fk_nguoi_dung_vai_tro FOREIGN KEY (vai_tro_id) REFERENCES vai_tro (id)
);

CREATE TABLE benh_nhan (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten        VARCHAR(100) NOT NULL,
    gioi_tinh     VARCHAR(10)  NOT NULL CHECK (gioi_tinh IN ('Nam', 'Nữ', 'Khác')),
    nam_sinh      INT          NOT NULL,
    dia_chi       VARCHAR(255),
    so_dien_thoai VARCHAR(15)  NOT NULL UNIQUE  -- chuoi, de giu so 0 dau
);




CREATE TABLE danh_sach_kham (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    ngay_kham  DATE        NOT NULL UNIQUE,
    trang_thai VARCHAR(20) NOT NULL DEFAULT 'DANG_LAP'
               CHECK (trang_thai IN ('DANG_LAP', 'DA_HOAN_TAT')),
    y_ta_id    INT         NOT NULL,
    CONSTRAINT fk_dsk_y_ta FOREIGN KEY (y_ta_id) REFERENCES nguoi_dung (id)
);


CREATE TABLE lich_kham (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    benh_nhan_id      INT         NOT NULL,
    danh_sach_kham_id INT         NULL,
    ngay_kham         DATE        NOT NULL,
    hinh_thuc         VARCHAR(20) NOT NULL CHECK (hinh_thuc IN ('ONLINE', 'TAI_QUAY')),
    trang_thai        VARCHAR(20) NOT NULL DEFAULT 'DA_DANG_KY'
                      CHECK (trang_thai IN ('DA_DANG_KY', 'TRONG_DANH_SACH', 'DA_KHAM', 'DA_THANH_TOAN', 'DA_HUY')),
    da_gui_sms        BOOLEAN     NOT NULL DEFAULT FALSE,
    CONSTRAINT uq_lich_kham_bn_ngay UNIQUE (benh_nhan_id, ngay_kham),
    CONSTRAINT fk_lich_kham_benh_nhan FOREIGN KEY (benh_nhan_id) REFERENCES benh_nhan (id),
    CONSTRAINT fk_lich_kham_dsk FOREIGN KEY (danh_sach_kham_id) REFERENCES danh_sach_kham (id)
        ON DELETE SET NULL
);


CREATE TABLE phieu_kham (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    lich_kham_id INT          NOT NULL UNIQUE,
    bac_si_id    INT          NOT NULL,
    ngay_kham    DATE         NOT NULL,
    trieu_chung  TEXT         NOT NULL,
    du_doan_benh VARCHAR(255) NOT NULL,
    CONSTRAINT fk_phieu_kham_lich_kham FOREIGN KEY (lich_kham_id) REFERENCES lich_kham (id),
    CONSTRAINT fk_phieu_kham_bac_si FOREIGN KEY (bac_si_id) REFERENCES nguoi_dung (id)
);


CREATE TABLE chi_tiet_don_thuoc (
    phieu_kham_id INT            NOT NULL,
    thuoc_id      INT            NOT NULL,
    so_luong      INT            NOT NULL CHECK (so_luong > 0),
    cach_dung     VARCHAR(255)   NOT NULL,
    don_gia       DECIMAL(12, 0) NOT NULL CHECK (don_gia >= 0),
    PRIMARY KEY (phieu_kham_id, thuoc_id),
    CONSTRAINT fk_ctdt_phieu_kham FOREIGN KEY (phieu_kham_id) REFERENCES phieu_kham (id)
        ON DELETE CASCADE,
    CONSTRAINT fk_ctdt_thuoc FOREIGN KEY (thuoc_id) REFERENCES thuoc (id)
);


CREATE TABLE hoa_don (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    phieu_kham_id   INT            NOT NULL UNIQUE,
    thu_ngan_id     INT            NOT NULL,
    ngay_thanh_toan DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tien_kham       DECIMAL(12, 0) NOT NULL CHECK (tien_kham >= 0),
    tien_thuoc      DECIMAL(12, 0) NOT NULL DEFAULT 0 CHECK (tien_thuoc >= 0),
    tong_tien       DECIMAL(12, 0) NOT NULL CHECK (tong_tien >= 0),
    CONSTRAINT fk_hoa_don_phieu_kham FOREIGN KEY (phieu_kham_id) REFERENCES phieu_kham (id),
    CONSTRAINT fk_hoa_don_thu_ngan FOREIGN KEY (thu_ngan_id) REFERENCES nguoi_dung (id)
);


CREATE INDEX idx_hoa_don_ngay ON hoa_don (ngay_thanh_toan);
CREATE INDEX idx_phieu_kham_ngay ON phieu_kham (ngay_kham);


INSERT INTO vai_tro (ma, ten) VALUES
    ('Y_TA', 'Y tá'),
    ('BAC_SI', 'Bác sĩ'),
    ('THU_NGAN', 'Thu ngân'),
    ('QUAN_TRI', 'Quản trị viên');

INSERT INTO quy_dinh (ma, ten, gia_tri) VALUES
    ('SO_BN_TOI_DA', 'Số bệnh nhân khám tối đa mỗi ngày', '40'),
    ('TIEN_KHAM', 'Tiền khám (VNĐ)', '100000');

INSERT INTO don_vi (ten) VALUES ('Viên'), ('Chai'), ('Vỉ');


INSERT INTO thuoc (ten, don_gia, don_vi_id) VALUES
    ('Paracetamol 500mg', 1000, 1),
    ('Efferalgan 500mg', 3000, 1),
    ('Panadol Extra', 15000, 3),
    ('Ibuprofen 400mg', 1200, 1),
    ('Amoxicillin 500mg', 1500, 1),
    ('Cefuroxime 500mg', 6000, 1),
    ('Azithromycin 250mg', 5000, 1),
    ('Metronidazole 250mg', 700, 1),
    ('Cetirizine 10mg', 800, 1),
    ('Loratadine 10mg', 1000, 1),
    ('Omeprazole 20mg', 2000, 1),
    ('Domperidone 10mg', 700, 1),
    ('Loperamide 2mg', 600, 1),
    ('Berberin 100mg', 5000, 3),
    ('Dexamethasone 0.5mg', 300, 1),
    ('Prednisolone 5mg', 500, 1),
    ('Salbutamol 2mg', 400, 1),
    ('Ambroxol 30mg', 800, 1),
    ('Acetylcysteine 200mg', 1500, 1),
    ('Alpha Choay 4.2mg', 20000, 3),
    ('Vitamin C 500mg', 500, 1),
    ('Vitamin 3B', 12000, 3),
    ('Canxi D3', 25000, 3),
    ('Amlodipine 5mg', 1000, 1),
    ('Metformin 500mg', 800, 1),
    ('Siro ho Prospan 100ml', 85000, 2),
    ('Siro Bổ phế 125ml', 35000, 2),
    ('Nước muối sinh lý 0.9% 500ml', 5000, 2),
    ('Thuốc nhỏ mắt V.Rohto 13ml', 55000, 2),
    ('Povidone iodine 10% 20ml', 25000, 2);


INSERT INTO nguoi_dung (ho_ten, username, password, vai_tro_id) VALUES
    ('Quản trị viên', 'admin',
     'pbkdf2:sha256:1000000$GOeO8Ldh8DRandDs$52bd414c31c88310fc31773476fa1b64221dba6f252e8c0d43764e4dd82e5afa', 4),
    ('Nguyễn Thị Y Tá', 'yta',
     'pbkdf2:sha256:1000000$r9nKjXeHZknF1zhv$e254d67d7f10a45420e99581cbeafa27cb93261045bb82a66b60b6213bee3ba0', 1),
    ('Trần Văn Bác Sĩ', 'bacsi',
     'pbkdf2:sha256:1000000$9bV7xQAUi5Thpsov$7b03027356d49319bb69db1a36b8cc29bb2163114977ff202d380a1b132949ae', 2),
    ('Lê Thị Thu Ngân', 'thungan',
     'pbkdf2:sha256:1000000$Z1ukzNiqaQJPMR43$42670e25b3b136b02df63f0413ab841f11484dd736b604022a3a9f4e5aa9e953', 3);


SELECT (SELECT COUNT(*) FROM thuoc) AS so_thuoc,
       (SELECT COUNT(*) FROM don_vi) AS so_don_vi,
       (SELECT COUNT(*) FROM nguoi_dung) AS so_nguoi_dung,
       (SELECT gia_tri FROM quy_dinh WHERE ma = 'SO_BN_TOI_DA') AS so_bn_toi_da;
