"""Route của 5c-2: Nhiệm Vụ Đường, Diễn Võ Trường, Tàng Kinh Các, Bảo Khố, địa điểm cấp Đại."""
from flask import abort, request

from game import combat, cong_phap as cph, cultivation as cv, su_kien as sk, the_gioi as tg, tong_mon as tm
from models import (ChienDau, Character, CongPhapSoHuu, HoSo, TienTrinhTheGioi, TongMon, VatPhamSoHuu, db,
                    ghi_thang)

# Chỗ đặt địa điểm cấp Đại trên bản đồ (x%, y%), theo thứ tự mốc.
CHO_DIA_DIEM = ((10, 17), (90, 33), (48, 52), (9, 64), (38, 76), (91, 61))
MUC = {"ngoai_mon": (("nhiem_vu", "Nhiệm Vụ Đường"), ("dien_vo", "Diễn Võ Trường"), ("tang_kinh", "Tàng Kinh Các")),
       "noi_mon": (("bao_kho", "Bảo Khố"), ("tang_kinh", "Tàng Kinh Các"))}
TEN_DICH = ("Yêu thú", "Tán tu chặn đường", "Đạo tặc", "Yêu lang", "Tà tu")
TEN_DONG_MON = ("Sư huynh", "Sư tỷ", "Sư đệ", "Sư muội")


def dang_ky(app, nhan_vat, kho, them_vat_pham, render, bao, realms, roots, stats, thu_muc_cong_phap,
            thu_muc_su_kien, viet_loi_ke):
    """Gắn route vào app. Trả về hàm bo_sung(ban_do) thêm dữ liệu 5c-2 vào context bản đồ."""

    def cap_bac():
        """Thứ hạng chức vị, -1 nếu tông môn chưa mở."""
        return tm.BAC.index(db.session.get(TongMon, 1).chuc_vi) if tm.load() else -1

    def mo_muc(noi):
        return bool(tg.load()) and cap_bac() >= tm.BAC.index(noi)

    def tang_doi_thu(chenh):
        return max(1, min(cv.max_level(realms), db.session.get(Character, 1).level + chenh))

    def dau(ten, chenh):
        level, r = tang_doi_thu(chenh), app.rng
        return combat.dau_tap(nhan_vat()[0], stats, level, cv.vi_tri(level, realms)[0],
                              [x["ti_le"] for x in roots["bac"]], ten,
                              r.choice(("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")), r)

    def bang_nhiem_vu(cfg):
        t, ho_so, cd = db.session.get(TongMon, 1), db.session.get(HoSo, 1), db.session.get(ChienDau, 1)
        khoa = f"nv-{ho_so.thang_tu_luyen}-{t.luot}-{cd.so_tran}"
        mau = tg.chon_mau(tg.load_nhiem_vu(), khoa, len(cfg["nhiem_vu"]))
        return [{**muc, **{"viec": m}} for muc, m in zip(cfg["nhiem_vu"], mau)]

    def cong_cong_hien(so):
        t = db.session.get(TongMon, 1)
        t.cong_hien_tich_luy += so
        t.cong_hien_kha_dung += so

    def cong_phap_doi(cfg):
        """Công pháp đổi được ở Tàng Kinh Các theo chức vị, hợp linh căn và đủ cảnh giới."""
        t, ho_so, char = db.session.get(TongMon, 1), db.session.get(HoSo, 1), db.session.get(Character, 1)
        pham = cfg["tang_kinh"]["pham"]["ngoai_mon" if t.chuc_vi == "ngoai_mon" else "noi_mon"]
        da_co = {x.ma for x in CongPhapSoHuu.query.all()}
        i = cv.vi_tri(char.level, realms)[0]
        return {ma: {**m, "gia_ch": tg.gia_doi(m["gia"], cfg["tang_kinh"]["he_so_gia"])}
                for ma, m in cph.load_cong_phap(thu_muc_cong_phap)[0].items()
                if m["pham"] in pham and ma not in da_co and cph.hop_he(m, ho_so.linh_can)
                and cph.du_canh_gioi(m, i, realms)}

    def do_bao_kho(cfg):
        return {ma: {**m, "gia_ch": tg.gia_doi(m["gia"], cfg["bao_kho"]["he_so_gia"])}
                for ma, m in kho()[0].items() if m["pham"] in cfg["bao_kho"]["pham"]}

    # ---------- Địa điểm cấp Đại ----------

    def dia_diem_mo(cfg):
        """{mã: (mục nội dung, x, y)} các địa điểm đã đạt mốc và chưa lấy."""
        char = db.session.get(Character, 1)
        da_lay = db.session.get(TienTrinhTheGioi, 1).da_lay
        noi_dung = {m["ma"]: m for m in sk.load_su_kien(thu_muc_su_kien)[0].get("dai", [])}
        moc = sorted(cfg["dia_diem"]["moc"].items(), key=lambda x: (x[1], x[0]))
        return {ma: (noi_dung[ma], *CHO_DIA_DIEM[i % len(CHO_DIA_DIEM)])
                for i, (ma, level) in enumerate(moc)
                if ma in noi_dung and ma not in da_lay and char.level >= level}

    def su_kien_cua(muc):
        thang = db.session.get(HoSo, 1).thang_tu_luyen  # đổi biến thể theo thời gian
        return {"loai": "co_duyen", "cap": "dai", "ma": muc["ma"], "bv": thang % len(muc["bien_the"])}

    def bo_sung(bd):
        cfg = tg.load()
        bd.update(dia_diem=[], dai=None, muc=None, cac_muc=())
        if not cfg:
            return bd
        mo = dia_diem_mo(cfg)
        chon = (request.view_args or {}).get("dia_diem") or request.args.get("dia_diem")
        if chon in mo:
            cho = su_kien_cua(mo[chon][0])
            bd["dai"] = {**sk.mo_ta({"dai": [mo[chon][0]]}, cho), "ma": chon}
            bd["chon"] = None
            return bd
        bd["dia_diem"] = [{"ma": ma, "ten": m["ten"], "x": x, "y": y} for ma, (m, x, y) in mo.items()]
        noi = bd["chon"]["ma"] if bd["chon"] else None
        if noi not in MUC or not mo_muc(noi):
            return bd
        cac = MUC[noi]
        muc = request.args.get("muc")
        muc = muc if muc in dict(cac) else cac[0][0]
        bd.update(cac_muc=cac, muc=muc, noi_muc=noi,
                  danh_tieng=db.session.get(TienTrinhTheGioi, 1).danh_tieng)
        if muc == "nhiem_vu":
            bd["nhiem_vu"] = bang_nhiem_vu(cfg)
        elif muc == "dien_vo":
            bd["dien_vo"] = cfg["dien_vo"]
        elif muc == "tang_kinh":
            bd["tang_kinh"] = cong_phap_doi(cfg)
        else:
            bd["bao_kho"] = do_bao_kho(cfg)
        return bd

    def luot_tong_mon():
        """Trừ một lượt tông môn; trả về câu báo lỗi nếu không được."""
        t = db.session.get(TongMon, 1)
        if not t.luot:
            return "Chưa có lượt tông môn, hãy tu luyện thêm."
        t.luot -= 1
        return None

    def chon_muc(cfg, nhom):
        try:
            i = int(request.form.get("chon", ""))
            return cfg[nhom][i] if i >= 0 else abort(400)
        except (ValueError, IndexError):
            abort(400)

    @app.post("/ban-do/nhiem-vu")
    def nhiem_vu():
        if not mo_muc("ngoai_mon"):
            abort(404)
        cfg, cd = tg.load(), db.session.get(ChienDau, 1)
        muc = chon_muc(cfg, "nhiem_vu")
        viec = bang_nhiem_vu(cfg)[int(request.form["chon"])]["viec"]  # trước khi trừ lượt: đúng việc đang hiện
        if cd.duong_thuong:
            return bao("ban_do", "Đang dưỡng thương, không thể nhận nhiệm vụ.")
        loi = luot_tong_mon()
        if loi:
            return bao("ban_do", loi)
        cd.so_tran += 1
        ten = app.rng.choice(TEN_DICH)
        thang, d = dau(ten, muc["chenh_tang"])
        if thang:
            ch = app.rng.randint(*muc["cong_hien"])
            lt = app.rng.randint(*muc["linh_thach"])
            cong_cong_hien(ch)
            db.session.get(HoSo, 1).linh_thach += lt
            ghi_thang(ten)
            tin = f"{viec['ten']}: thắng {ten}, +{ch} cống hiến, +{lt} linh thạch. {viec['thang']}"
        else:
            chenh = d["level"] - db.session.get(Character, 1).level
            don = nhan_vat()[0].get("don_than", 0)
            cd.duong_thuong = round(combat.thang_duong_thuong(chenh) * (1 - don / 100))
            tin = f"{viec['ten']}: bại dưới tay {ten}, dưỡng thương {cd.duong_thuong} tháng. {viec['thua']}"
        db.session.commit()
        return bao("ban_do", tin.strip(), hieu_ung="co_duyen" if thang else "")

    @app.post("/ban-do/dien-vo")
    def dien_vo():
        if not mo_muc("ngoai_mon"):
            abort(404)
        muc = chon_muc(tg.load(), "dien_vo")
        loi = luot_tong_mon()
        if loi:
            return bao("ban_do", loi)
        ten = app.rng.choice(TEN_DONG_MON)
        if dau(ten, muc["chenh_tang"])[0]:  # thua không hậu quả
            ch = app.rng.randint(*muc["cong_hien"])
            cong_cong_hien(ch)
            db.session.get(TienTrinhTheGioi, 1).danh_tieng += muc["danh_tieng"]
            ghi_thang(ten)
            tin = f"Thắng {ten}: +{ch} cống hiến, +{muc['danh_tieng']} danh tiếng."
        else:
            tin = f"Thua {ten}. Đồng môn điểm tới là dừng, ngươi không hề hấn gì."
        db.session.commit()
        return bao("ban_do", tin)

    def tru_cong_hien(gia):
        t = db.session.get(TongMon, 1)
        if t.cong_hien_kha_dung < gia:
            return False
        t.cong_hien_kha_dung -= gia  # tích lũy giữ nguyên nên không tụt điều kiện thăng chức
        return True

    @app.post("/ban-do/tang-kinh/<ma>")
    def tang_kinh(ma):
        if not mo_muc("ngoai_mon"):
            abort(404)
        m = cong_phap_doi(tg.load()).get(ma)
        if m is None:
            return bao("ban_do", "Công pháp này chưa đổi được.")
        if not tru_cong_hien(m["gia_ch"]):
            return bao("ban_do", "Không đủ cống hiến khả dụng.")
        db.session.add(CongPhapSoHuu(ma=ma))
        db.session.commit()
        return bao("ban_do", f"Đã lĩnh ngộ {m['ten']}.", hieu_ung="mua")

    @app.post("/ban-do/bao-kho/<ma>")
    def bao_kho(ma):
        if not mo_muc("noi_mon"):
            abort(404)
        m = do_bao_kho(tg.load()).get(ma)
        if m is None:
            abort(404)
        if m["kieu"] == "phap_bao" and db.session.get(VatPhamSoHuu, ma):
            return bao("ban_do", "Bạn đã có pháp bảo này.")
        if not tru_cong_hien(m["gia_ch"]):
            return bao("ban_do", "Không đủ cống hiến khả dụng.")
        them_vat_pham(ma)
        db.session.commit()
        return bao("ban_do", f"Đã đổi {m['ten']}.", hieu_ung="mua")

    app.add_url_rule("/ban-do/dia-diem/<dia_diem>", "ban_do_dia_diem", lambda dia_diem: app.view_functions["ban_do_noi"](dia_diem))

    @app.post("/ban-do/dia-diem/<dia_diem>")
    def tham_hiem(dia_diem):
        cfg = tg.load()
        mo = dia_diem_mo(cfg) if cfg else {}
        if dia_diem not in mo:
            return bao("ban_do", "Nơi này không còn gì để tìm.")
        muc, chon = mo[dia_diem][0], request.form.get("chon", "")
        if chon not in ("xong", "can_than"):
            abort(400)
        cd, char, ho_so = db.session.get(ChienDau, 1), db.session.get(Character, 1), db.session.get(HoSo, 1)
        if cd.duong_thuong:
            return bao("ban_do", "Đang dưỡng thương, không thể thám hiểm.")
        if not cd.luot:
            return bao("ban_do", "Chưa có lượt lịch luyện, hãy tu luyện thêm.")
        cd.luot -= 1
        cho, data = su_kien_cua(muc), {"dai": [muc]}
        kq = sk.giai_quyet(data, cho, chon, char.level, char.tu_vi, ho_so.linh_thach, realms, app.rng)
        mo_ta = sk.mo_ta(data, cho)
        kq["text"] = viet_loi_ke(
            "co_duyen", kq["text"], cap="dai", su_kien=f"{mo_ta['ten']}. {mo_ta['noi_dung']}",
            lua_chon="xông thẳng vào" if chon == "xong" else "cẩn thận dò đường",
            ket_qua="lấy được cơ duyên, được thưởng" if kq["thanh_cong"] else "thất bại, chịu tổn thất")
        if kq["d_tu_vi"] > 0:
            char.level, char.tu_vi, _ = cv.cong_tu_vi(char.level, char.tu_vi, kq["d_tu_vi"], realms)
        else:
            char.tu_vi = max(0, char.tu_vi + kq["d_tu_vi"])
        ho_so.linh_thach = max(0, ho_so.linh_thach + kq["d_linh_thach"])
        dong = [f"{kq[k]:+d} {ten}" for k, ten in (("d_tu_vi", "tu vi"), ("d_linh_thach", "linh thạch")) if kq[k]]
        if kq["thanh_cong"]:
            tien = db.session.get(TienTrinhTheGioi, 1)
            tien.da_lay = tien.da_lay + [dia_diem]
            pham = cfg["dia_diem"]["thuong_phap_bao"]
            co = {x.ma for x in VatPhamSoHuu.query.all()}
            kha = [m for m in kho()[0].values() if m["kieu"] == "phap_bao" and m["pham"] == pham and m["ma"] not in co]
            if kha:
                mon = app.rng.choice(kha)
                them_vat_pham(mon["ma"])
                dong.append(f"Nhận pháp bảo: {mon['ten']} ({mon['pham']} phẩm)")
        db.session.commit()
        kt = {"tieu_de": "Đại cơ duyên" if kq["thanh_cong"] else "Thất bại", "text": kq["text"], "dong": dong}
        return render("ban_do", ket_tran=kt, hieu_ung="co_duyen" if kq["thanh_cong"] else "")

    return bo_sung
