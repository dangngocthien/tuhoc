"""Route của 5c-2: Nhiệm Vụ Đường, Diễn Võ Trường, Tàng Kinh Các, Bảo Khố, địa điểm cấp Đại."""
from flask import abort, request, url_for

from ban_do import NPC_O
from game import chan_truyen as ct, combat, cong_phap as cph, cultivation as cv, dai_bi as dbi, su_kien as sk, the_gioi as tg, tong_mon as tm
from models import (ChienDau, Character, ChoDiaDiem, CongPhapSoHuu, HoSo, KichBanDangChay, TienTrinhChanTruyen, TienTrinhTheGioi,
                    TongMon, VatPhamSoHuu, db, ghi_thang)

# Chỗ đặt địa điểm cấp Đại trên bản đồ (x%, y%), theo thứ tự mốc.
CHO_DIA_DIEM = ((10, 17), (90, 33), (48, 52), (9, 64), (38, 76), (91, 61), (74, 18), (13, 41), (68, 57), (93, 88))
MUC = {"ngoai_mon": (("nhiem_vu", "Nhiệm Vụ Đường"), ("dien_vo", "Diễn Võ Trường"), ("tang_kinh", "Tàng Kinh Các")),
       "noi_mon": (("bao_kho", "Bảo Khố"), ("ban_menh", "Bản Mệnh"),
                   ("tran_tong", "Trấn Tông Điện"), ("cam_dia", "Cấm Địa Tổ Sư"))}
# Mục trong Nội Môn chỉ mở khi đạt chức vị này.
MUC_CAN_BAC = {"ban_menh": "chan_truyen", "tran_tong": "chan_truyen", "cam_dia": "thanh_tu"}
# Mục chỉ hiện khi the_gioi.json có khóa này (không có = chưa mở).
MUC_CAN_KHOA = {"ban_menh": "chan_truyen", "tran_tong": "chan_truyen"}
TEN_DICH = ("Yêu thú", "Tán tu chặn đường", "Đạo tặc", "Yêu lang", "Tà tu")
TEN_DONG_MON = ("Sư huynh", "Sư tỷ", "Sư đệ", "Sư muội")
HE_DONG_MON = ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")
SO_SPRITE_DOI_THU = 4  # static/hinh/doi_thu/doi_thu_1..4.png


def dang_ky(app, nhan_vat, kho, them_vat_pham, render, bao, realms, roots, stats, thu_muc_cong_phap,
            thu_muc_su_kien, kich_ban_ds, thu_muc_tong_mon=tm.THU_MUC):
    """Gắn route vào app. Trả về (bo_sung, khi_xong, tang_goc):
    bo_sung(ban_do) thêm dữ liệu 5c-2 vào context bản đồ, hai hàm sau dùng cho kịch bản địa điểm."""

    def cap_bac():
        """Thứ hạng chức vị, -1 nếu tông môn chưa mở."""
        return tm.BAC.index(db.session.get(TongMon, 1).chuc_vi) if tm.load() else -1

    def mo_muc(noi):
        return bool(tg.load()) and cap_bac() >= tm.BAC.index(noi)

    def tang_doi_thu(chenh):
        return max(1, min(cv.max_level(realms), db.session.get(Character, 1).level + chenh))

    def dau(ten, chenh, he=None, level=None, nhat_ky=None):
        level, r = level or tang_doi_thu(chenh), app.rng
        return combat.dau_tap(nhan_vat()[0], stats, level, cv.vi_tri(level, realms)[0],
                              [x["ti_le"] for x in roots["bac"]], ten,
                              he or r.choice(HE_DONG_MON), r, nhat_ky)

    def doi_thu_dien_vo(cfg):
        """Đối thủ từng mức, bốc trước theo trạng thái (lượt, tháng) để hiện được và đấu đúng người đó."""
        t, ho_so = db.session.get(TongMon, 1), db.session.get(HoSo, 1)
        khoa = f"dv-{ho_so.thang_tu_luyen}-{t.luot}"
        ten_ds = tm.load_dong_mon(thu_muc_tong_mon)  # có đồng môn có tên thì dùng, không thì bốc tên chung
        ra = tg.chon_dong_mon(ten_ds, db.session.get(Character, 1).level, [m["chenh_tang"] for m in cfg["dien_vo"]],
                              ho_so.thang_tu_luyen, (dbi.load() or {}).get("tu_chat"), khoa, cv.max_level(realms))
        if ra:
            return [{**muc, **d, "ten_muc": muc["ten"], "level": d["level_hien"],
                     "tang": "%s tầng %s" % cv.ten_canh_gioi(d["level_hien"], realms)} for muc, d in zip(cfg["dien_vo"], ra)]
        ds = tg.chon_doi_thu(f"dv-{ho_so.thang_tu_luyen}-{t.luot}", len(cfg["dien_vo"]), TEN_DONG_MON, HE_DONG_MON, SO_SPRITE_DOI_THU)
        return [{**muc, **d, "ten_muc": muc["ten"], "tang": "%s tầng %s" % cv.ten_canh_gioi(tang_doi_thu(muc["chenh_tang"]), realms)}
                for muc, d in zip(cfg["dien_vo"], ds)]

    def bang_nhiem_vu(cfg):
        t, ho_so, cd = db.session.get(TongMon, 1), db.session.get(HoSo, 1), db.session.get(ChienDau, 1)
        khoa = f"nv-{ho_so.thang_tu_luyen}-{t.luot}-{cd.so_tran}"
        mau = tg.chon_mau(tg.load_nhiem_vu(), khoa, len(cfg["nhiem_vu"]))
        return [{**muc, **{"viec": m}} for muc, m in zip(cfg["nhiem_vu"], mau)]

    def cong_cong_hien(so):
        t = db.session.get(TongMon, 1)
        t.cong_hien_tich_luy += so
        t.cong_hien_kha_dung += so

    def cau_hinh_ct(cfg):
        """Cấu hình đồ Chân truyền nếu đã đạt chức vị và có số liệu, không thì None."""
        return cfg.get("chan_truyen") if cfg and mo_muc("chan_truyen") else None

    def cong_phap_doi(cfg):
        """Công pháp đổi được ở Tàng Kinh Các theo chức vị, hợp linh căn và đủ cảnh giới."""
        t, ho_so, char = db.session.get(TongMon, 1), db.session.get(HoSo, 1), db.session.get(Character, 1)
        # Chức cao vẫn vào được các tầng dưới: gộp phẩm của mọi bậc đã đạt.
        ctc = cau_hinh_ct(cfg)
        pham = set(cfg["tang_kinh"]["pham"]["ngoai_mon"])
        if t.chuc_vi != "ngoai_mon":
            pham |= set(cfg["tang_kinh"]["pham"]["noi_mon"])
        if ctc:
            pham |= set(ctc["tang_kinh_pham"])
        da_co = {x.ma for x in CongPhapSoHuu.query.all()}
        i = cv.vi_tri(char.level, realms)[0]
        return {ma: {**m, "gia_ch": tg.gia_doi(m["gia"], cfg["tang_kinh"]["he_so_gia"])}
                for ma, m in cph.load_cong_phap(thu_muc_cong_phap)[0].items()
                if m["pham"] in pham and ma not in da_co and cph.hop_he(m, ho_so.linh_can)
                and cph.du_canh_gioi(m, i, realms)}

    def tang_kinh_cac(cfg):
        """4 tầng Tàng Kinh Các (mỗi tầng một phẩm): tầng nào đã mở, tầng đang xem và công pháp trên tầng đó."""
        ctc = cfg.get("chan_truyen") or {}
        bac = (("ngoai_mon", "Ngoại môn", cfg["tang_kinh"]["pham"]["ngoai_mon"]),
               ("noi_mon", "Nội môn", cfg["tang_kinh"]["pham"]["noi_mon"]),
               ("chan_truyen", "Chân truyền", ctc.get("tang_kinh_pham", [])))
        ds = []
        for so, pham in enumerate(("Phàm", "Hoàng", "Huyền", "Địa"), 1):
            can = [(ma, ten) for ma, ten, cac in bac if pham in cac]
            ds.append({"so": so, "pham": pham, "mo": any(mo_muc(ma) for ma, _ in can),
                       "can": can[0][1] if can else None})
        so = request.args.get("tang", type=int)
        tang = ds[so - 1] if so in (1, 2, 3, 4) else ds[0]
        mon = {ma: m for ma, m in cong_phap_doi(cfg).items() if m["pham"] == tang["pham"]} if tang["mo"] else {}
        return {"ds": ds, "tang": tang, "mon": mon}

    def do_bao_kho(cfg):
        ctc = cau_hinh_ct(cfg)
        pham = ctc["bao_kho_pham"] if ctc else cfg["bao_kho"]["pham"]
        rieng = set(ctc["tran_tong"]["ma"]) if ctc else set()  # Trấn Tông Chi Bảo chỉ mượn, không đổi
        return {ma: {**m, "gia_ch": tg.gia_doi(m["gia"], cfg["bao_kho"]["he_so_gia"])}
                for ma, m in kho()[0].items() if m["pham"] in pham and ma not in rieng}

    def cam_dia_ds():
        """Trạng thái Cấm Địa Tổ Sư: đã lấy, số tháng còn ẩn, đã có kịch bản chưa."""
        cho = db.session.get(ChoDiaDiem, "cam_dia")
        thang = db.session.get(HoSo, 1).thang_tu_luyen
        kb = kich_ban_ds.get("dia_diem_cam_dia")
        return {"da_lay": "cam_dia" in db.session.get(TienTrinhTheGioi, 1).da_lay,
                "cho": ct.thang_con(cho.thang_hien_lai, thang) if cho else 0,
                "ten": kb["nd"]["ten"] if kb else None}

    def ban_menh_ds(ctc):
        tien, ds = db.session.get(TienTrinhChanTruyen, 1), kho()[0]
        canh = cv.vi_tri(db.session.get(Character, 1).level, realms)[0]
        return {"da_chon": ds.get(tien.ban_menh), "he_so": round(ct.he_so_ban_menh(ctc, canh), 2),
                "ung_vien": [ds[x.ma] for x in VatPhamSoHuu.query.all() if x.ma in ds and ds[x.ma]["kieu"] == "phap_bao"],
                "cong_hien": ctc["ban_menh"]["cong_hien"]}

    def tran_tong_ds(ctc):
        tien, ds = db.session.get(TienTrinhChanTruyen, 1), kho()[0]
        con = ct.thang_con(tien.thang_het_muon, db.session.get(HoSo, 1).thang_tu_luyen)
        co = {x.ma for x in VatPhamSoHuu.query.all()}
        return {"dang_muon": ds.get(tien.muon) if con else None, "con": con,
                "ds": [ds[m] for m in ctc["tran_tong"]["ma"] if m in ds and ds[m]["kieu"] == "phap_bao" and m not in co],
                "han_thang": ctc["tran_tong"]["han_thang"], "cong_hien": ctc["tran_tong"]["cong_hien"]}

    # ---------- Địa điểm cấp Đại ----------

    def dia_diem_mo(cfg):
        """{mã: (mục nội dung, x, y)} địa điểm đã đạt mốc, chưa lấy, có kịch bản và không đang chờ hiện lại."""
        char = db.session.get(Character, 1)
        da_lay = db.session.get(TienTrinhTheGioi, 1).da_lay
        du_lieu = sk.load_su_kien(thu_muc_su_kien)[0]
        noi_dung = {m["ma"]: m for cap in ("dai", "thien") for m in du_lieu.get(cap, [])}
        moc = sorted(cfg["dia_diem"]["moc"].items(), key=lambda x: (x[1], x[0]))
        thang = db.session.get(HoSo, 1).thang_tu_luyen
        cho = {c.ma for c in ChoDiaDiem.query.filter(ChoDiaDiem.thang_hien_lai > thang)}
        return {ma: (noi_dung[ma], *CHO_DIA_DIEM[i % len(CHO_DIA_DIEM)])
                for i, (ma, level) in enumerate(moc)
                if ma in noi_dung and f"dia_diem_{ma}" in kich_ban_ds and ma not in cho
                and ma not in da_lay and char.level >= level}

    def cot_truyen_o(cfg, ma_noi):
        """Cốt truyện đã mở, đặt ở `ma_noi`, có kịch bản: [{ma, ten}]."""
        ds = cfg.get("cot_truyen")
        if not ds:
            return []
        t = db.session.get(TongMon, 1)
        ch1 = tm.load_noi_dung(thu_muc_tong_mon).get("npc")
        gap = tm.npc_da_gap(t.chuc_vi, ch1 if isinstance(ch1, list) else [], NPC_O, tm.load_npc(thu_muc_tong_mon))
        tien = db.session.get(TienTrinhTheGioi, 1)
        mo = tg.cot_truyen_mo(ds, tien.da_thang, tien.da_lay, gap)
        return [{"ma": ma, "ten": kich_ban_ds[ma]["nd"]["ten"]} for ma in mo
                if ma in kich_ban_ds and ds[ma]["noi"] == ma_noi]

    def su_kien_cua(muc):
        thang = db.session.get(HoSo, 1).thang_tu_luyen  # đổi biến thể theo thời gian
        return {"loai": "co_duyen", "cap": "thien" if muc["ma"].startswith("thien") else "dai", "ma": muc["ma"], "bv": thang % len(muc["bien_the"])}

    def bo_sung(bd):
        cfg = tg.load()
        bd.update(dia_diem=[], dai=None, muc=None, cac_muc=(), cot_truyen=[])
        if not cfg:
            return bd
        mo = dia_diem_mo(cfg)
        chon = (request.view_args or {}).get("dia_diem") or request.args.get("dia_diem")
        if chon in mo:
            cho = su_kien_cua(mo[chon][0])
            bd["dai"] = {**sk.mo_ta({cho["cap"]: [mo[chon][0]]}, cho), "ma": chon}
            bd["chon"] = None
            return bd
        bd["dia_diem"] = [{"ma": ma, "ten": m["ten"], "x": x, "y": y} for ma, (m, x, y) in mo.items()]
        noi = bd["chon"]["ma"] if bd["chon"] else None
        if noi:
            bd["cot_truyen"] = cot_truyen_o(cfg, noi)
            if noi == "noi_mon":  # Chân truyền, Thánh tử là chức vị: chuyện của họ kể ở Nội Môn
                for bac in ("chan_truyen", "thanh_tu"):
                    if mo_muc(bac):
                        bd["cot_truyen"] += cot_truyen_o(cfg, bac)
        if noi not in MUC or not mo_muc(noi):
            return bd
        cac = tuple(m for m in MUC[noi] if MUC_CAN_KHOA.get(m[0], "dia_diem") in cfg
                    and (m[0] not in MUC_CAN_BAC or mo_muc(MUC_CAN_BAC[m[0]]))
                    and (m[0] != "cam_dia" or "cam_dia" in cfg["dia_diem"]["moc"]))
        muc = request.args.get("muc")
        muc = muc if muc in dict(cac) else None
        bd.update(cac_muc=cac, muc=muc, noi_muc=noi,
                  danh_tieng=db.session.get(TienTrinhTheGioi, 1).danh_tieng)
        if muc is None:
            return bd
        if muc == "nhiem_vu":
            bd["nhiem_vu"] = bang_nhiem_vu(cfg)
        elif muc == "dien_vo":
            bd["dien_vo"] = doi_thu_dien_vo(cfg)
        elif muc == "tang_kinh":
            bd["tang_kinh"] = tang_kinh_cac(cfg)
        elif muc == "cam_dia":
            bd["cam_dia"] = cam_dia_ds()
        elif muc == "ban_menh":
            bd["ban_menh"] = ban_menh_ds(cfg["chan_truyen"])
        elif muc == "tran_tong":
            bd["tran_tong"] = tran_tong_ds(cfg["chan_truyen"])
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
        cfg = tg.load()
        chon_muc(cfg, "dien_vo")
        muc = doi_thu_dien_vo(cfg)[int(request.form["chon"])]  # trước khi trừ lượt: đúng người đang hiện
        loi = luot_tong_mon()
        if loi:
            return bao("ban_do", loi)
        ten = muc["ten"]
        nhat_ky = []
        thang_dv = dau(ten, muc["chenh_tang"], muc["he"], muc.get("level"), nhat_ky)[0]
        if thang_dv:  # thua không hậu quả
            ch = app.rng.randint(*muc["cong_hien"])
            cong_cong_hien(ch)
            db.session.get(TienTrinhTheGioi, 1).danh_tieng += muc["danh_tieng"]
            ghi_thang(ten)
            tin = f"Thắng {ten}: +{ch} cống hiến, +{muc['danh_tieng']} danh tiếng."
        else:
            tin = f"Thua {ten}. Đồng môn điểm tới là dừng, ngươi không hề hấn gì."
        db.session.commit()
        # giao diện phát lại trận (static/chien_dau.js); hiệu ứng thắng do nó tự lo
        tran = {"thang": thang_dv, "tin": tin, "nhat_ky": nhat_ky,
                "ta": {"ten": "Ngươi", "he": nhan_vat()[0]["he"], "hinh": url_for("static", filename="hinh/khung_dau/ta.png")},
                "dich": {"ten": ten, "he": muc["he"], "cong_phap": muc.get("cong_phap") or "",
                         "hinh": url_for("static", filename=f"hinh/khung_dau/doi_thu_{muc['sprite']}.png")}}
        return bao("ban_do", tin, tran_dau=tran)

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

    @app.post("/ban-do/ban-menh/<ma>")
    def ban_menh(ma):
        ctc = cau_hinh_ct(tg.load())
        if not ctc:
            abort(404)
        tien, ds = db.session.get(TienTrinhChanTruyen, 1), kho()[0]
        x = db.session.get(VatPhamSoHuu, ma)
        if tien.ban_menh:
            return bao("ban_do", "Ngươi đã có bản mệnh, không thể đổi.")
        if x is None or ds.get(ma, {}).get("kieu") != "phap_bao":
            return bao("ban_do", "Hãy chọn một pháp bảo đang có.")
        if not tru_cong_hien(ctc["ban_menh"]["cong_hien"]):
            return bao("ban_do", "Không đủ cống hiến khả dụng.")
        tien.ban_menh, x.deo = ma, False
        db.session.commit()
        return bao("ban_do", f"{ds[ma]['ten']} đã nhận chủ làm bản mệnh.", hieu_ung="mua")

    @app.post("/ban-do/tran-tong/<ma>")
    def tran_tong(ma):
        ctc = cau_hinh_ct(tg.load())
        if not ctc or ma not in ctc["tran_tong"]["ma"]:
            abort(404)
        tien, ds, ho_so = db.session.get(TienTrinhChanTruyen, 1), kho()[0], db.session.get(HoSo, 1)
        if ds.get(ma, {}).get("kieu") != "phap_bao":
            abort(404)
        if ct.thang_con(tien.thang_het_muon, ho_so.thang_tu_luyen):
            return bao("ban_do", "Ngươi đang mượn một món, hãy đợi hết hạn.")
        if db.session.get(VatPhamSoHuu, ma):
            return bao("ban_do", "Ngươi đã có pháp bảo này.")
        if not tru_cong_hien(ctc["tran_tong"]["cong_hien"]):
            return bao("ban_do", "Không đủ cống hiến khả dụng.")
        tien.muon, tien.thang_het_muon = ma, ho_so.thang_tu_luyen + ctc["tran_tong"]["han_thang"]
        db.session.commit()
        return bao("ban_do", f"Đã mượn {ds[ma]['ten']} trong {ctc['tran_tong']['han_thang']} tháng tu luyện.", hieu_ung="mua")

    app.add_url_rule("/ban-do/dia-diem/<dia_diem>", "ban_do_dia_diem", lambda dia_diem: app.view_functions["ban_do_noi"](dia_diem))

    @app.post("/ban-do/dia-diem/<dia_diem>")
    def tham_hiem(dia_diem):
        cfg = tg.load()
        if not cfg or dia_diem not in dia_diem_mo(cfg):
            return bao("ban_do", "Nơi này không còn gì để tìm.")
        return vao_dia_diem(dia_diem)

    @app.post("/ban-do/cot-truyen/<ma>")
    def cot_truyen(ma):
        cfg = tg.load()
        if not cfg or ma not in (cfg.get("cot_truyen") or {}):
            abort(404)
        if ma not in {c["ma"] for c in cot_truyen_o(cfg, cfg["cot_truyen"][ma]["noi"])}:
            return bao("ban_do", "Câu chuyện này chưa tới lúc.")
        if KichBanDangChay.query.filter_by(xong=False).first():
            return bao("ban_do", "Hãy hoàn thành sự kiện đang dở trước.")
        if db.session.get(ChienDau, 1).duong_thuong:
            return bao("ban_do", "Đang dưỡng thương, chưa thể nghe chuyện này.")
        app.mo_kich_ban(ma)
        return bao("ban_do", "Câu chuyện bắt đầu.")

    @app.post("/ban-do/cam-dia")
    def cam_dia():
        cfg = tg.load()
        if not cfg or not mo_muc("thanh_tu") or "cam_dia" not in cfg["dia_diem"]["moc"]:
            abort(404)
        st = cam_dia_ds()
        if not st["ten"] or st["da_lay"] or st["cho"]:
            return bao("ban_do", "Cấm Địa lúc này không thể vào.")
        return vao_dia_diem("cam_dia")

    def vao_dia_diem(dia_diem):
        if KichBanDangChay.query.filter_by(xong=False).first():
            return bao("ban_do", "Hãy hoàn thành sự kiện đang dở trước.")
        cd = db.session.get(ChienDau, 1)
        if cd.duong_thuong:
            return bao("ban_do", "Đang dưỡng thương, không thể thám hiểm.")
        if not cd.luot:
            return bao("ban_do", "Chưa có lượt lịch luyện, hãy tu luyện thêm.")
        cd.luot -= 1
        app.mo_kich_ban(f"dia_diem_{dia_diem}")  # commit cả việc trừ lượt
        return bao("ban_do", "Ngươi đã bước vào, không còn đường lui.")

    def tang_goc(ma_kb):
        """Địch ở địa điểm mạnh theo mốc của nơi đó, không theo tầng người chơi."""
        cfg = tg.load()
        return cfg["dia_diem"]["moc"].get(ma_kb.removeprefix("dia_diem_")) if cfg and ma_kb.startswith("dia_diem_") else None

    def khi_xong(ma_kb, ket_qua):
        """Kịch bản địa điểm kết thúc: thắng thì mất hẳn và thưởng pháp bảo, thua thì ẩn một thời gian."""
        cfg = tg.load()
        if cfg and ma_kb in (cfg.get("cot_truyen") or {}):  # xem xong thì thôi, kết quả nào cũng vậy
            tien = db.session.get(TienTrinhTheGioi, 1)
            tien.da_lay = tien.da_lay + [ma_kb]
            return []
        if not cfg or not ma_kb.startswith("dia_diem_"):
            return []
        ma = ma_kb.removeprefix("dia_diem_")
        if ket_qua == "that_bai":
            den = db.session.get(HoSo, 1).thang_tu_luyen + app.rng.randint(*cfg["dia_diem"].get("hoi_sau", (1, 24)))
            db.session.merge(ChoDiaDiem(ma=ma, thang_hien_lai=den))
            return ["Nơi này đã ẩn đi. Một ngày nào đó nó sẽ hiện ra lần nữa."]
        tien = db.session.get(TienTrinhTheGioi, 1)
        tien.da_lay = tien.da_lay + [ma]
        pham = cfg["dia_diem"]["thuong_phap_bao"]
        co = {x.ma for x in VatPhamSoHuu.query.all()}
        rieng = set((cfg.get("chan_truyen") or {}).get("tran_tong", {}).get("ma", []))  # Trấn Tông Chi Bảo chỉ mượn
        kha = [m for m in kho()[0].values()
               if m["kieu"] == "phap_bao" and m["pham"] == pham and m["ma"] not in co and m["ma"] not in rieng]
        if not kha:
            return []
        mon = app.rng.choice(kha)
        them_vat_pham(mon["ma"])
        return [f"Nhận pháp bảo: {mon['ten']} ({mon['pham']} phẩm)"]

    return bo_sung, khi_xong, tang_goc
