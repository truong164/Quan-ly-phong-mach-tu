
function hienSoCho(ngay) {
    const el = document.getElementById('soCho');
    if (!el || !ngay) return;

    fetch(`/api/so-cho?ngay=${ngay}`).then(res => res.json()).then(data => {
        if (data.da_chot) {
            el.className = 'fw-semibold text-danger';
            el.innerText = 'Ngày này đã chốt danh sách';
        } else if (data.con_lai === 0) {
            el.className = 'fw-semibold text-danger';
            el.innerText = `Đã đủ ${data.toi_da} bệnh nhân`;
        } else {
            el.className = 'fw-semibold text-success';
            el.innerText = `Còn ${data.con_lai}/${data.toi_da} chỗ`;
        }
    });
}


function timBenhNhan() {
    const sdt = document.getElementById('so_dien_thoai').value.trim();
    const kq = document.getElementById('ketQuaTim');
    if (!sdt) {
        alert('Vui lòng nhập số điện thoại!');
        return;
    }

    fetch(`/api/benh-nhan?sdt=${encodeURIComponent(sdt)}`).then(res => {
        if (res.status === 404) {
            kq.className = 'small mb-2 text-primary';
            kq.innerText = 'Bệnh nhân mới, vui lòng nhập thông tin.';
            return null;
        }
        return res.json();
    }).then(bn => {
        if (!bn) return;
        document.getElementById('ho_ten').value = bn.ho_ten;
        document.getElementById('nam_sinh').value = bn.nam_sinh;
        document.getElementById('dia_chi').value = bn.dia_chi;
        document.querySelectorAll('input[name=gioi_tinh]').forEach(r => r.checked = (r.value === bn.gioi_tinh));
        kq.className = 'small mb-2 text-success';
        kq.innerText = 'Đã tìm thấy bệnh nhân cũ.';
    });
}


function themThuoc() {
    const chon = document.getElementById('chonThuoc');
    const opt = chon.options[chon.selectedIndex];
    const soLuong = parseInt(document.getElementById('soLuong').value);
    const cachDung = document.getElementById('cachDung').value.trim();

    if (!opt.value) {
        alert('Vui lòng chọn thuốc!');
        return;
    }
    if (!(soLuong >= 1 && soLuong <= 1000)) {
        alert('Số lượng phải từ 1 đến 1000!');
        return;
    }
    if (!cachDung) {
        alert('Vui lòng nhập cách dùng!');
        return;
    }
    if (document.querySelector(`#bangDon tr[data-id="${opt.value}"]`)) {
        alert('Thuốc này đã có trong đơn!');
        return;
    }

    const tr = document.createElement('tr');
    tr.dataset.id = opt.value;
    tr.appendChild(oBang('', 'stt'));
    tr.appendChild(oBang(opt.dataset.ten, null, 'thuoc_id', opt.value));
    tr.appendChild(oBang(opt.dataset.donVi));
    tr.appendChild(oBang(soLuong, null, 'so_luong', soLuong));
    tr.appendChild(oBang(cachDung, null, 'cach_dung', cachDung));

    const td = document.createElement('td');
    td.innerHTML = '<button type="button" class="btn btn-sm text-danger" onclick="xoaThuoc(this)">&#10005;</button>';
    tr.appendChild(td);

    document.getElementById('bangDon').appendChild(tr);
    danhSoThuTu();

    chon.selectedIndex = 0;
    document.getElementById('soLuong').value = '';
    document.getElementById('cachDung').value = '';
}


function oBang(chu, lop, ten, giaTri) {
    const td = document.createElement('td');
    td.textContent = chu;
    if (lop) td.className = lop;
    if (ten) {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = ten;
        input.value = giaTri;
        td.appendChild(input);
    }
    return td;
}

function xoaThuoc(nut) {
    if (confirm('Xóa thuốc này khỏi đơn?')) {
        nut.closest('tr').remove();
        danhSoThuTu();
    }
}

function danhSoThuTu() {
    document.querySelectorAll('#bangDon tr').forEach((tr, i) => tr.querySelector('.stt').textContent = i + 1);
}
