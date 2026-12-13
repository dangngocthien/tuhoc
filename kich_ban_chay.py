"""Chạy kịch bản từng bước, lưu tiến trình vào bảng KichBanDangChay. Logic đồ thị ở game/kich_ban.py.

Mỗi bước (mở kịch bản, hoặc một lần chọn) áp hiệu ứng và lưu trong MỘT lần commit.
Hiệu ứng `thuong` chỉ là biến của kịch bản; khi kịch bản kết thúc, số đó cộng vào số tháng dưỡng thương (ChienDau).
Popup hiển thị gọi lại hai route JSON này (giai đoạn sau).
"""
from flask import abort, jsonify, request

from game import combat, cultivation as cv, kich_ban as kb, vat_pham as vp
from models import ChienDau, Character, HoSo, KichBanDangChay, TongMon, db


def dang_ky(app, ds, nhan_vat, them_vat_pham, realms, roots, stats, khi_xong, tang_goc=lambda ma: None):
    """Gắn route vào app. `ds` = {ma: {"kb", "nd"}} từ game/kich_ban_nap.py.
    `tang_goc(ma)`: tầng cố định làm gốc cho địch của kịch bản; None thì tính theo tầng người chơi.
    `khi_xong(ma, ket_qua)` chạy khi kịch bản kết thúc (trước commit), trả về dòng báo. Trả về hàm `mo(ma)` -> id lượt chạy."""

    def nang_luc():
        char, ho_so = db.session.get(Character, 1), db.session.get(HoSo, 1)
        return {"level": char.level, "linh_thach": ho_so.linh_thach}

    def dau(chenh, goc=None):
        char, r = db.session.get(Character, 1), app.rng
        level = max(1, min(cv.max_level(realms), (goc or char.level) + chenh))
        return combat.dau_tap(nhan_vat()[0], stats, level, cv.vi_tri(level, realms)[0],
                              [x["ti_le"] for x in roots["bac"]], "Đối thủ",
                              r.choice(("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")), r)[0]

    def ap_dung(hieu_ung):
        """Áp hiệu ứng ngoài engine, trả về danh sách dòng báo thay đổi."""
        char, ho_so, tm = db.session.get(Character, 1), db.session.get(HoSo, 1), db.session.get(TongMon, 1)
        dong = []
        for h in hieu_ung:
            so = h.get("so", 0)
            if h["loai"] == "linh_thach":
                ho_so.linh_thach = max(0, ho_so.linh_thach + so)
                dong.append(f"{so:+d} linh thạch")
            elif h["loai"] == "cong_hien":
                if so > 0:
                    tm.cong_hien_tich_luy += so
                    tm.cong_hien_kha_dung += so
                else:  # như khảo hạch: chỉ trừ phần khả dụng, ngưỡng thăng chức không bị trừ
                    tm.cong_hien_kha_dung = max(0, tm.cong_hien_kha_dung + so)
                dong.append(f"{so:+d} cống hiến")
            elif h["loai"] == "tu_vi":
                if so > 0:
                    char.level, char.tu_vi, _ = cv.cong_tu_vi(char.level, char.tu_vi, so, realms)
                else:
                    char.tu_vi = max(0, char.tu_vi + so)
                dong.append(f"{so:+d} tu vi")
            else:
                them_vat_pham(h["ma"])
                dong.append(f"Nhận {vp.load()[0].get(h['ma'], {}).get('ten', h['ma'])}")
        return dong

    app.kich_ban_rieng = {}  # ma -> (hien(row), chon(row, ma)) cho lượt không theo đồ thị (Đại Bỉ)
    app.ap_dung_hieu_ung = ap_dung

    def doan(k, e):
        """Lời kể của một mục nhật ký (bỏ qua mục ghi lại lựa chọn)."""
        if "chon" in e:
            return []
        n, x = k["kb"]["nut"][e["nut"]], k["nd"]["nut"][e["nut"]]
        ra = [x["loi_ke"]]
        if "dau" in n:
            ra.append(x["thang" if e["thang"] else "thua"])
        elif "kiem_tra" in n:
            ra.append(x["dung" if e["thang"] else "sai"])
        return ra

    def hien(row, loi_ke=None, thay_doi=()):
        k = ds[row.ma]
        nut = row.state["nut"]
        if loi_ke is None:
            loi_ke = [k["nd"]["nut"][nut]["loi_ke"]]
        nhan = k["nd"]["nut"][nut].get("nhan", {})
        lc = [] if row.xong else [{"ma": m, "nhan": nhan[m]} for m in kb.lua_chon_hien(k["kb"], row.state, nang_luc())]
        return {"id": row.id, "ten": k["nd"]["ten"], "xong": row.xong, "ket_qua": row.ket_qua,
                "loi_ke": loi_ke, "lua_chon": lc, "thay_doi": list(thay_doi)}

    def chay_buoc(row, chon):
        """Chạy một bước, lưu trạng thái. Trả về dict hiển thị, hoặc None nếu lựa chọn không hợp lệ."""
        k = ds[row.ma]
        goc = tang_goc(row.ma)
        kq = kb.chay(k["kb"], row.state, chon, nang_luc(), lambda chenh: dau(chenh, goc), app.rng)
        if kq is None:
            return None
        thay_doi = ap_dung(kq["hieu_ung"])
        row.state = kq["state"]
        if kq["xong"]:
            row.xong, row.ket_qua = True, kq["ket_qua"]
            if kq["state"]["thuong"]:
                db.session.get(ChienDau, 1).duong_thuong += kq["state"]["thuong"]
                thay_doi.append(f"Thương nặng: cần dưỡng thương thêm {kq['state']['thuong']} tháng")
            thay_doi += khi_xong(row.ma, row.ket_qua)
        db.session.commit()
        return hien(row, [t for e in kq["nhat_ky"] for t in doan(k, e)], thay_doi)

    def mo(ma):
        """Bắt đầu một lượt chạy mới (gọi từ khảo hạch, bí cảnh...), chạy tới nút đầu cần chọn. Trả về id."""
        if ma not in ds:
            raise KeyError(f"Không có kịch bản '{ma}'")
        row = KichBanDangChay(ma=ma, state=kb.bat_dau())
        db.session.add(row)
        chay_buoc(row, None)
        return row.id

    def tim(luot_id):
        row = db.session.get(KichBanDangChay, luot_id)
        if row is not None and row.ma in app.kich_ban_rieng:
            return row
        if row is None or row.ma not in ds or row.state["nut"] not in ds[row.ma]["kb"]["nut"]:
            abort(404)  # lượt không có, hoặc kịch bản đã bị đổi/xóa sau khi lưu
        return row

    @app.get("/kich-ban/<int:luot_id>")
    def kich_ban_xem(luot_id):
        row = tim(luot_id)
        return jsonify(app.kich_ban_rieng[row.ma][0](row) if row.ma in app.kich_ban_rieng else hien(row))

    @app.post("/kich-ban/<int:luot_id>/chon")
    def kich_ban_chon(luot_id):
        row = tim(luot_id)
        if row.ma in app.kich_ban_rieng:
            kq = app.kich_ban_rieng[row.ma][1](row, request.form.get("chon", ""))
        else:
            kq = None if row.xong else chay_buoc(row, request.form.get("chon", ""))
        if kq is None:
            return jsonify({"loi": "Kịch bản đã kết thúc hoặc lựa chọn không hợp lệ."}), 400
        return jsonify(kq)

    return mo
