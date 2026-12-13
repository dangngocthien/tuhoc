"""Bản đồ thế giới và các route tông môn. Logic ở game/tong_mon.py, game/khao_hach.py."""
import random
from datetime import date

from flask import abort, request

import config
from game import (bi_canh as bc, combat, cultivation as cv, khao_hach as kh, loi_ke_api, the_gioi as tg, tong_mon as tm)
from models import (ChienDau, Character, CongBiCanh, HoSo, KeThu, KichBanDangChay, LoiThoaiNpc, TienTrinhChanTruyen, TongMon,
                    VatPhamSoHuu, db)

# Địa điểm: (mã, tên, x%, y%, bậc cần có). Bậc None = ai cũng tới được.
NOI = (
    ("vu_cong_duong", "Vụ Công Đường", 17, 72, "tap_dich"),
    ("khu_tap_dich", "Khu Tạp Dịch", 36, 87, "tap_dich"),
    ("phuong_thi", "Phường Thị Chân Núi", 57, 85, "tap_dich"),
    ("khao_hach_dai", "Khảo Hạch Đài", 48, 63, "tap_dich"),
    ("tien_thanh", "Tiên Thành", 83, 76, None),
    ("son_mach", "Sơn Mạch", 82, 46, None),
    ("ngoai_mon", "Ngoại Môn", 28, 46, "ngoai_mon"),
    ("noi_mon", "Nội Môn", 58, 34, "noi_mon"),
    ("chan_truyen", "Chân Truyền Phong", 30, 22, "chan_truyen"),
    ("thanh_tu", "Thánh Tử Điện", 55, 11, "thanh_tu"),
)
MO_TA = {
    "vu_cong_duong": "Nơi đệ tử nhận việc vặt đổi điểm cống hiến.",
    "khu_tap_dich": "Dãy nhà tập thể dưới chân núi, linh khí loãng nhất tông môn.",
    "phuong_thi": "Khu buôn bán do tông môn lập, thu mua đồ của đệ tử.",
    "khao_hach_dai": "Đài đá nơi tổ chức khảo hạch thăng chức.",
    "tien_thanh": "Thành lớn trung lập, ai cũng vào được.",
    "son_mach": "Núi rừng ngoài tông môn, nơi lịch luyện.",
    "ngoai_mon": "Động phủ đá lưng chừng núi, có tụ linh trận cấp thấp.",
    "noi_mon": "Động phủ độc lập trên núi chính, linh khí dày đặc.",
}
# Chỗ đặt cổng bí cảnh trên bản đồ (x%, y%).
CHO_CONG = ((20, 33), (79, 22), (70, 62), (20, 58), (79, 91))
HE = ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ")
NPC_O = {"phan_dien": "vu_cong_duong", "dong_minh": "khu_tap_dich", "dan_duong": "khao_hach_dai"}


def dang_ky(app, thu_muc, nhan_vat, kho, render, bao, realms, roots, stats, kich_ban_ds):
    """Gắn route vào app. Trả về các hàm app.py cần dùng khi hấp thụ và khi vẽ trang."""

    def dong():
        return db.session.get(TongMon, 1)

    def bac(cfg):
        # Bậc chưa khai báo số liệu thì dùng tạm số của Ngoại môn.
        return cfg["bac"].get(dong().chuc_vi) or cfg["bac"]["ngoai_mon"]

    def linh_khi():
        cfg = tm.load()
        return bac(cfg)["linh_khi"] if cfg else 1.0

    def cong_bi_canh(thang_truoc, ho_so):
        """Đóng cổng hết hạn, thử mở cổng mới. Trả về thông báo."""
        cfg = bc.load()
        if not cfg:
            return []
        thang = ho_so.thang_tu_luyen
        CongBiCanh.query.filter(CongBiCanh.thang_het <= thang).delete()
        canh = bc.ma_canh_gioi(realms[cv.vi_tri(db.session.get(Character, 1).level, realms)[0]]["name"])
        moi = bc.sinh(cfg, list(kich_ban_ds), canh, thang_truoc, thang, [c.ma for c in CongBiCanh.query.all()], app.rng)
        tin = []
        for ma in moi:
            db.session.add(CongBiCanh(ma=ma, thang_het=thang + cfg["ton_tai"]))
            loai = "đại bí cảnh" if bc.la_lon(ma) else "bí cảnh"
            tin.append(("up", f"Một cổng {loai} vừa mở: {kich_ban_ds[ma]['nd']['ten']}. Xem trên bản đồ."))
        return tin

    def ke_thu_tai_xuat(dich):
        """Phản diện của chương vừa khảo hạch nuốt hận thành kẻ thù cũ (chỉ khi the_gioi.json có khóa tai_xuat)."""
        cfg = tg.load()
        npc = tm.phan_dien_chuong(tm.load_npc(thu_muc), tm.BAC.index(dich))
        if (not cfg or not cfg.get("tai_xuat") or not npc or KeThu.query.count() >= combat.CD["ke_thu_toi_da"]
                or KeThu.query.filter_by(ten=npc["ten"]).first()):
            return []
        he = npc["he"] if npc.get("he") in HE else app.rng.choice(HE)
        level = min(cv.max_level(realms), db.session.get(Character, 1).level + cfg["tai_xuat"]["them_tang"])
        db.session.add(KeThu(ten=npc["ten"], he=he, level=level, thang=db.session.get(HoSo, 1).thang_tu_luyen,
                             bac=combat.quay_linh_can([x["ti_le"] for x in roots["bac"]], app.rng)))
        return [f"{npc['ten']} nuốt hận, trở thành kẻ thù cũ của ngươi."]

    def khi_xong(ma, ket_qua):
        """Kịch bản khảo hạch kết thúc: đạt thì thăng chức; phản diện của chương thành kẻ thù cũ."""
        t, cfg = dong(), tm.load()
        dich = tm.bac_ke(t.chuc_vi)
        k = cfg["khao_hach"].get(dich) if cfg else None
        if not k or k.get("kich_ban") != ma:
            return []
        tin = ke_thu_tai_xuat(dich)
        if ket_qua not in ("dat", "dat_top"):
            return tin
        t.chuc_vi, t.dan_du = dich, 0
        return [f"Thăng chức {tm.TEN_BAC[dich]}"] + tin

    def hap_thu(diem, thang_truoc, ho_so, them_vat_pham):
        """Cổng bí cảnh, lương, đan, lượt tông môn và mở kỳ khảo hạch sau khi tu luyện `diem` tháng. Trả về thông báo."""
        tin = cong_bi_canh(thang_truoc, ho_so)
        cfg = tm.load()
        if not cfg:
            return tin
        t, b = dong(), bac(cfg)
        if b["luong"]:
            ho_so.linh_thach += b["luong"] * diem
            tin.append(("gain", f"Lương {tm.TEN_BAC[t.chuc_vi].lower()}: +{b['luong'] * diem} linh thạch"))
        t.luot, t.thang_du = tm.cong_luot(cfg, t.luot, t.thang_du, diem)
        so_dan, t.dan_du = tm.phat_dan(b, t.dan_du, diem)
        ds = kho()[0]
        if so_dan and b["dan"]["ma"] in ds:
            for _ in range(so_dan):
                them_vat_pham(b["dan"]["ma"])
                db.session.flush()
            tin.append(("gain", f"Tông môn phát {so_dan} {ds[b['dan']['ma']]['ten']}."))
        if not t.khao_hach:
            ma = tm.mo_ky(cfg, t.chuc_vi, db.session.get(Character, 1).level, t.cong_hien_tich_luy,
                          thang_truoc, ho_so.thang_tu_luyen)
            kich_ban = cfg["khao_hach"][ma].get("kich_ban") if ma else None
            if kich_ban:  # bắt buộc: popup toàn màn hình mở ngay
                if kich_ban in kich_ban_ds:
                    app.mo_kich_ban(kich_ban)
                    tin.append(("up", f"Kỳ khảo hạch {tm.TEN_BAC[ma]} bắt đầu."))
            elif ma:
                t.khao_hach = {"ma": ma, "buoc": 0}
                tin.append(("up", f"Kỳ khảo hạch {tm.TEN_BAC[ma]} đã mở, hãy tới Khảo Hạch Đài."))
        return tin + app.dai_bi_hap_thu(thang_truoc, ho_so)

    def chot_loi_thoai(ds, t, char, cr):
        """Chọn lời thoại từng NPC: lời API đã lưu cho mốc này, hoặc gọi API một lần (còn trần lượt mỗi ngày), hoặc lời viết sẵn."""
        khoa_api = config.gemini_api_key()
        for n in ds:
            khoa = n["khoa"] if "khoa" in n else {"gap_lan_dau": 0, "sau_thang_chuc": tm.BAC.index(t.chuc_vi), "sau_dot_pha": cr}[n["moc"]]
            hang = LoiThoaiNpc.query.filter_by(ma_npc=n["ma"], moc=n["moc"], khoa=khoa).first()
            hom_nay = date.today().isoformat()
            if (hang is None and n["loi"] and khoa_api and loi_ke_api.dung_loi_thoai()
                    and LoiThoaiNpc.query.filter_by(ngay=hom_nay).count() < loi_ke_api.TRAN_LOI_THOAI):
                gan = [] if not loi_ke_api.SO_CAU_NHO else [r.cau for r in LoiThoaiNpc.query.filter(
                    LoiThoaiNpc.ma_npc == n["ma"], LoiThoaiNpc.cau != "").order_by(LoiThoaiNpc.id.desc()).limit(loi_ke_api.SO_CAU_NHO)]
                cau = loi_ke_api.viet_npc(
                    khoa_api, the={**n["the"], "ten": n["ten"], "chuc_danh": n["chuc_danh"]}, moc=n["moc"], mau=n["loi"],
                    canh_gioi="%s tầng %s" % cv.ten_canh_gioi(char.level, realms), chuc_vi=tm.TEN_BAC[t.chuc_vi], da_noi=gan)
                hang = LoiThoaiNpc(ma_npc=n["ma"], moc=n["moc"], khoa=khoa, cau=cau or "", ngay=hom_nay)  # lỗi cũng lưu: gọi một lần, không thử lại
            if hang is None and n["moc"] == "sau_dot_pha":
                hang = LoiThoaiNpc(ma_npc=n["ma"], moc=n["moc"], khoa=khoa, cau="")
            if hang is not None:
                if n["moc"] == "sau_dot_pha":
                    hang.da_xem = True  # nói một lần rồi trở lại lời thường
                db.session.add(hang)
                if hang.cau:
                    n["loi"] = hang.cau
        db.session.commit()
        return ds

    app.chot_loi_thoai = chot_loi_thoai  # Đại Bỉ dùng chung (mỗi mục có thể kèm "khoa")

    def context(ket_qua=None):
        cfg, t, nd = tm.load(), dong(), tm.load_noi_dung(thu_muc)
        ho_so, char = db.session.get(HoSo, 1), db.session.get(Character, 1)
        cap = tm.BAC.index(t.chuc_vi)
        noi = [{"ma": m, "ten": ten, "x": x, "y": y, "mo": can is None or (bool(cfg) and tm.BAC.index(can) <= cap),
                "bao": m == "khao_hach_dai" and bool(t.khao_hach)} for m, ten, x, y, can in NOI]
        chon = (request.view_args or {}).get("slug", "").replace("-", "_") or request.args.get("noi")
        chon = next((n for n in noi if n["ma"] == chon and n["mo"]), None)
        ra = {"cfg": bool(cfg), "noi": noi, "chon": chon, "chuc_vi": tm.TEN_BAC[t.chuc_vi], "tm": t,
              "ket_qua": ket_qua, "npc": [], "mo_ta": ""}
        cong = CongBiCanh.query.filter(CongBiCanh.thang_het > ho_so.thang_tu_luyen).order_by(CongBiCanh.id).all()
        ra["cong"] = [{"id": c.id, "ten": kich_ban_ds[c.ma]["nd"]["ten"], "lon": bc.la_lon(c.ma),
                       "con": c.thang_het - ho_so.thang_tu_luyen, "x": x, "y": y}
                      for c, (x, y) in zip([c for c in cong if c.ma in kich_ban_ds], CHO_CONG)]
        if cfg:
            ra.update(luot_toi_da=cfg["luot_toi_da"], thang_moi_luot=cfg["thang_moi_luot"])
        if not chon:
            return ra
        ma = chon["ma"]
        ra["mo_ta"] = tm.chu(nd, "dia_diem", ma, mac_dinh=MO_TA.get(ma, ""))
        cr = cv.vi_tri(char.level, realms)[0]
        vua_dot_pha = LoiThoaiNpc.query.filter_by(ma_npc="*", moc="dot_pha", khoa=cr).first() is not None
        da_noi = {r.ma_npc for r in LoiThoaiNpc.query.filter_by(moc="sau_dot_pha", khoa=cr, da_xem=True)}
        ra["npc"] = chot_loi_thoai(
            tm.npc_hien(ma, t.chuc_vi, nd.get("npc") if isinstance(nd.get("npc"), list) else [], NPC_O,
                        tm.load_npc(thu_muc), dot_pha=da_noi if vua_dot_pha else None), t, char, cr)
        if cfg and ma == "phuong_thi":
            ds, so, _ = kho()
            cac_pham = list(cfg_pham(cfg))
            loai = request.args.get("loai")
            loai = loai if loai in ("dan_duoc", "phu", "thu_mua") else "dan_duoc"
            pham = request.args.get("pham")
            pham = pham if pham in cac_pham else "tat_ca"
            loc = lambda m: pham == "tat_ca" or m["pham"] == pham
            ra.update(loai=loai, pham_loc=pham, cac_pham=cac_pham,
                      ban_ra=[m for m in ds.values() if m["kieu"] == loai and m["pham"] in cac_pham and loc(m)],
                      thu_mua=[{**ds[m], "so_luong": x.so_luong, "deo": x.deo,
                                "gia_thu": ds[m]["gia"] * cfg["thu_mua_phan_tram"] // 100}
                               for m, x in so.items() if loc(ds[m])])
        if cfg and ma == "khao_hach_dai":
            ra.update(khao_hach_context(cfg, nd, t, char, ho_so))
            ra["dai_bi"] = app.dai_bi_xem(ho_so, t.chuc_vi)
        return ra

    def cfg_pham(cfg):
        pham = ("Phàm", "Hoàng", "Huyền")
        return pham[:pham.index(bac(cfg)["pham_ban"]) + 1]

    def khao_hach_context(cfg, nd, t, char, ho_so):
        ma = t.khao_hach["ma"] if t.khao_hach else tm.bac_ke(t.chuc_vi)
        k = cfg["khao_hach"].get(ma)
        if not k:
            return {"ky": None}
        ten_tv = cv.ten_canh_gioi(k["level"], realms)
        ky = {"ten": tm.chu(nd, "khao_hach", ma, "ten", mac_dinh=f"Khảo hạch {tm.TEN_BAC[ma]}"),
              "can_tu_vi": f"{ten_tv[0]} tầng {ten_tv[1]}", "du_tu_vi": char.level >= k["level"],
              "can_cong_hien": k["cong_hien"], "du_cong_hien": t.cong_hien_tich_luy >= k["cong_hien"],
              "chu_ky": k["chu_ky"], "con": tm.ky_sau(k["chu_ky"], ho_so.thang_tu_luyen) - ho_so.thang_tu_luyen,
              "buoc": None}
        if t.khao_hach and t.khao_hach["buoc"] < len(k["buoc"]):
            b = k["buoc"][t.khao_hach["buoc"]]
            mac = {"do_bia": "Đo bia đá", "bien_co": "Biến cố", "loi_dai": "Lôi đài"}[b["loai"]]
            chu = lambda *kk, d="": tm.chu(nd, "khao_hach", ma, "buoc", b["ma"], *kk, mac_dinh=d)
            lua = []
            for m, c in b.get("lua_chon", {}).items():
                ghi = [f"-{c[x]} {y}" for x, y in (("mat_cong_hien", "cống hiến"), ("mat_linh_thach", "linh thạch"))
                       if c.get(x)] + (["phải giao đấu"] if "tran_chenh_tang" in c else [])
                lua.append({"ma": m, "nhan": chu("lua_chon", m, "nhan", d=m.replace("_", " ")),
                            "ghi": ", ".join(ghi), "du": ho_so.linh_thach >= c.get("mat_linh_thach", 0)})
            ky["buoc"] = {"ten": chu("ten", d=mac), "mo_ta": chu("mo_ta"), "lua_chon": lua,
                          "so": t.khao_hach["buoc"] + 1, "tong": len(k["buoc"]),
                          "nut": {"do_bia": "Đặt tay lên bia đá", "loi_dai": "Lên lôi đài"}.get(b["loai"])}
        return {"ky": ky}

    def ve(noi, ket_qua=None, **kwargs):
        return render("ban_do", ban_do=context(ket_qua), noi_mac_dinh=noi, **kwargs)

    @app.post("/ban-do/bi-canh/<int:cong_id>")
    def vao_bi_canh(cong_id):
        cong, cd = db.session.get(CongBiCanh, cong_id), db.session.get(ChienDau, 1)
        if cong is None or cong.ma not in kich_ban_ds or cong.thang_het <= db.session.get(HoSo, 1).thang_tu_luyen:
            return bao("ban_do", "Cổng này đã đóng.")
        if KichBanDangChay.query.filter_by(xong=False).first():
            return bao("ban_do", "Hãy hoàn thành sự kiện đang dở trước.")
        if cd.duong_thuong:
            return bao("ban_do", "Đang dưỡng thương, không thể vào bí cảnh.")
        if not cd.luot:
            return bao("ban_do", "Chưa có lượt lịch luyện, hãy tu luyện thêm.")
        cd.luot -= 1
        ma = cong.ma
        db.session.delete(cong)
        app.mo_kich_ban(ma)  # commit cả việc trừ lượt và đóng cổng
        return bao("ban_do", "Cổng khép lại sau lưng.")

    @app.post("/ban-do/viec-vat")
    def viec_vat():
        cfg = tm.load()
        if not cfg:
            abort(404)
        t = dong()
        if not t.luot:
            return bao("ban_do", "Chưa có lượt tông môn, hãy tu luyện thêm.")
        t.luot -= 1
        diem = app.rng.randint(*cfg["viec_vat"]["cong_hien"])
        t.cong_hien_tich_luy += diem
        t.cong_hien_kha_dung += diem
        nd = tm.load_noi_dung(thu_muc)
        ds = [x for x in nd.get("viec_vat", []) if isinstance(x, dict) and x.get("ten")]
        v = app.rng.choice(ds) if ds else {"ten": "Việc vặt"}
        db.session.commit()
        return bao("ban_do", f"{v['ten']}: +{diem} cống hiến. {tm.chu(v, 'ket_qua')}".strip(), hieu_ung="mua")

    @app.post("/ban-do/ban/<ma>")
    def ban_do_ban(ma):
        cfg = tm.load()
        ds = kho()[0]
        x = db.session.get(VatPhamSoHuu, ma)
        if not cfg or ma not in ds or x is None:
            abort(404)
        if ma == db.session.get(TienTrinhChanTruyen, 1).ban_menh:
            return bao("ban_do", "Pháp bảo bản mệnh không thể bán.")
        if x.deo:
            return bao("ban_do", "Hãy tháo món này ở Kho Đồ trước khi bán.")
        gia = ds[ma]["gia"] * cfg["thu_mua_phan_tram"] // 100
        db.session.get(HoSo, 1).linh_thach += gia
        x.so_luong -= 1
        if x.so_luong <= 0:
            db.session.delete(x)
        db.session.commit()
        return bao("ban_do", f"Đã bán {ds[ma]['ten']}: +{gia} linh thạch.", hieu_ung="mua")

    @app.post("/ban-do/khao-hach")
    def thi():
        cfg, t = tm.load(), dong()
        if not cfg or not t.khao_hach:
            return bao("ban_do", "Hiện không có khảo hạch nào đang mở.")
        ma, i = t.khao_hach["ma"], t.khao_hach["buoc"]
        k = cfg["khao_hach"].get(ma)
        if not k or i >= len(k["buoc"]) or request.form.get("buoc") != str(i):
            if not k or i >= len(k["buoc"]):  # số liệu đã đổi: hủy kỳ đang dở
                t.khao_hach = None
                db.session.commit()
            return bao("ban_do", "Bước này đã qua, hãy xem lại Khảo Hạch Đài.")
        nd = tm.load_noi_dung(thu_muc)
        char, ho_so, b = db.session.get(Character, 1), db.session.get(HoSo, 1), k["buoc"][i]
        dong_kq = []

        def dau(chenh):
            level = max(1, min(cv.max_level(realms), char.level + chenh))
            phan_dien = next((x["ten"] for x in nd.get("npc", []) if isinstance(x, dict)
                              and x.get("vai") == "phan_dien" and x.get("ten")), "Quản sự")
            ten = phan_dien if b["loai"] == "bien_co" else "Đệ tử dự khảo"
            r = app.rng
            d = combat.tao_dich(stats, level, cv.vi_tri(level, realms)[0],
                                combat.quay_linh_can([x["ti_le"] for x in roots["bac"]], r),
                                {"ten": ten, "he": r.choice(("Kim", "Mộc", "Thủy", "Hỏa", "Thổ"))}, r)
            thang = combat.danh(nhan_vat()[0], d, r)
            canh, tang = cv.ten_canh_gioi(level, realms)
            dong_kq.append(f"{'Thắng' if thang else 'Thua'} {ten} ({canh} tầng {tang}, hệ {d['he']}).")
            return thang

        chon = request.form.get("chon", "")
        kq = kh.giai(b, chon, char.level, ho_so.linh_thach, dau)
        if kq is None:
            return bao("ban_do", "Lựa chọn không hợp lệ hoặc không đủ linh thạch.")
        mat_ch = min(t.cong_hien_kha_dung, kq["mat_cong_hien"])
        t.cong_hien_kha_dung -= mat_ch
        ho_so.linh_thach -= kq["mat_linh_thach"]
        if mat_ch:
            dong_kq.append(f"-{mat_ch} cống hiến khả dụng")
        if kq["mat_linh_thach"]:
            dong_kq.append(f"-{kq['mat_linh_thach']} linh thạch")

        goc = ("khao_hach", ma, "buoc", b["ma"]) + (("lua_chon", chon) if b["loai"] == "bien_co" else ())
        khoa = "ket_qua" if b["loai"] == "bien_co" else "thanh_cong"
        if not kq["qua"]:
            khoa = "that_bai"
        text = tm.chu(nd, *goc, khoa, mac_dinh="Ngươi đã vượt qua." if kq["qua"] else "Ngươi thất bại.")
        tieu_de, hieu_ung = ("Vượt ải" if kq["qua"] else "Trượt khảo hạch"), ("mua" if kq["qua"] else "")
        if not kq["qua"]:
            t.khao_hach = None
            dong_kq.append(f"Chờ kỳ sau (còn {tm.ky_sau(k['chu_ky'], ho_so.thang_tu_luyen) - ho_so.thang_tu_luyen} tháng).")
        elif i + 1 < len(k["buoc"]):
            t.khao_hach = {"ma": ma, "buoc": i + 1}
        else:
            t.khao_hach, t.chuc_vi, t.dan_du = None, ma, 0
            tieu_de, hieu_ung = f"Thăng chức {tm.TEN_BAC[ma]}", "thang_chuc"
            dong_kq.append(tm.chu(nd, "khao_hach", ma, "do", mac_dinh="Sương mù tan, một vùng núi mới hiện ra."))
        db.session.commit()
        return ve("khao_hach_dai", {"tieu_de": tieu_de, "text": text, "dong": dong_kq}, hieu_ung=hieu_ung)

    return context, linh_khi, hap_thu, khi_xong
