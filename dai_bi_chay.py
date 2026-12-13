"""Chạy Tông Môn Đại Bỉ: mở kỳ khi qua chu kỳ, chạy từng vòng qua popup kịch bản dùng chung, lưu bảng xếp hạng.

Tiến trình của người dự lưu ở KichBanDangChay (ma="dai_bi") nên đóng trang vào lại vẫn đúng vòng.
Popup gọi /kich-ban/<id> như kịch bản thường; kich_ban_chay chuyển các lượt "dai_bi" sang đây.
Logic bảng đấu ở game/dai_bi.py.
"""
import copy
import random

from game import combat, cultivation as cv, dai_bi as dbi, tong_mon as tm, vat_pham as vp
from models import Character, DaiBiKy, HoSo, KichBanDangChay, TienTrinhTheGioi, TongMon, db

MA = "dai_bi"
TEN = "Tông Môn Đại Bỉ"
NUT = "Bước lên đài"
MAC_DINH = {
    "mo_man": "Tông môn mở đại hội, đệ tử các phong tụ họp trước lôi đài.",
    "vong_1": "Vòng một: mỗi người lần lượt chạm vào bia đá đo tu vi, chỉ nửa số người đứng đầu được vào vòng sau.",
    "vong_2": "Vòng hai: đấu loại trực tiếp, thua là rời đài.",
    "vong_3": "Vòng ba: những người còn lại tranh ngôi đứng đầu.",
    "bia_qua": "Bia đá sáng rực, ngươi vượt qua vòng đo tu vi.",
    "bia_rot": "Ánh sáng bia đá không đủ, ngươi dừng bước ở vòng đo tu vi.",
    "thang": "Ngươi đánh bại {doi_thu} và đi tiếp.",
    "thua": "Ngươi bại dưới tay {doi_thu} và rời đài.",
    "vo_dich": "Ngươi đứng trên đỉnh lôi đài, cả tông môn chứng kiến.",
    "hang": "Kết quả: {hang}.",
}


def dang_ky(app, nhan_vat, realms, roots, stats):
    """Gắn lượt "dai_bi" vào popup chung. Đặt app.dai_bi_hap_thu và app.dai_bi_xem cho bản đồ."""

    def lay(nd, khoa, **thay):
        x = nd.get("loi_ke", {}).get(khoa)
        if isinstance(x, list):
            x = app.rng.choice([t for t in x if isinstance(t, str) and t.strip()] or [None])
        if not (isinstance(x, str) and x.strip()):
            x = MAC_DINH[khoa]
        for k, v in thay.items():
            x = x.replace("{" + k + "}", str(v))
        return x

    def lay_hang(nd, nhan):
        x = nd.get("loi_ke", {}).get("hang")
        x = x.get(nhan) if isinstance(x, dict) else None
        x = x if isinstance(x, str) and x.strip() else MAC_DINH["hang"]
        return x.replace("{hang}", dbi.ten_hang(nhan))

    def tham_chieu():
        nd = tm.load_noi_dung()
        ch1 = nd.get("npc") if isinstance(nd.get("npc"), list) else []
        return {x["ma"]: x for x in ch1 + tm.load_npc() if isinstance(x, dict) and x.get("ma")}

    def tao_bang(cfg, ky, thang, level, ta):
        return dbi.sinh_bang(cfg, dbi.load_noi_dung(), ky, thang, level, cv.max_level(realms), tham_chieu(), ta)

    def dang_mo():
        return KichBanDangChay.query.filter_by(ma=MA, xong=False).first()

    def luu_ky(ky, thang, st, tham_gia):
        db.session.add(DaiBiKy(ky=ky, thang=thang, tham_gia=tham_gia, xep_hang=dbi.xep_hang(st)))

    def hap_thu(thang_truoc, ho_so):
        """Sau khi tu luyện: tới kỳ thì mở Đại Bỉ. Trả về các dòng báo."""
        cfg = dbi.load()
        if not cfg or not dbi.qua_ky(cfg["chu_ky"], thang_truoc, ho_so.thang_tu_luyen):
            return []
        thang = ho_so.thang_tu_luyen
        ky = thang // cfg["chu_ky"]
        if dang_mo() or DaiBiKy.query.filter_by(ky=ky).first():
            return []
        level = db.session.get(Character, 1).level
        if dbi.duoc_du(db.session.get(TongMon, 1).chuc_vi):
            st = dbi.bat_dau(tao_bang(cfg, ky, thang, level, ("Ngươi", nhan_vat()[0]["he"])))
            st.update(nut=MA, ky=ky, thang=thang,
                      loi_ke=[lay(dbi.load_noi_dung(), "mo_man"), lay(dbi.load_noi_dung(), "vong_1")])
            db.session.add(KichBanDangChay(ma=MA, state=st))
            db.session.flush()
            return [("up", f"{TEN} bắt đầu.")]
        st = dbi.bat_dau(tao_bang(cfg, ky, thang, level, None))
        dbi.chay_het(cfg, st, random.Random(f"{ky}:xem"))
        luu_ky(ky, thang, st, False)
        return [("note", f"{TEN} vừa diễn ra. Ngươi chưa phải đệ tử nên chỉ được xem bảng xếp hạng ở Khảo Hạch Đài.")]

    def xem(ho_so, chuc_vi):
        """Dữ liệu cho trang Khảo Hạch Đài; None nếu chưa mở tính năng."""
        cfg = dbi.load()
        if not cfg:
            return None
        cuoi = DaiBiKy.query.order_by(DaiBiKy.ky.desc()).first()
        thang = ho_so.thang_tu_luyen
        return {"chu_ky": cfg["chu_ky"], "con": dbi.ky_sau(cfg["chu_ky"], thang) - thang, "du": dbi.duoc_du(chuc_vi),
                "dang": dang_mo() is not None,
                "cuoi": {"ky": cuoi.ky, "tham_gia": cuoi.tham_gia, "xep_hang": cuoi.xep_hang} if cuoi else None}

    def loi_npc(ma, moc, ky):
        """Lời NPC lõi `ma` ở mốc Đại Bỉ `moc` (API viết một lần mỗi kỳ, hoặc lời viết sẵn); None nếu không có lời."""
        x = tham_chieu().get(ma)
        mau = tm.chu(x, "loi", moc) if x else ""
        if not mau:
            return None
        char = db.session.get(Character, 1)
        n = {"ma": ma, "ten": x["ten"], "chuc_danh": tm.chu(x, "chuc_danh"), "loi": mau, "moc": moc, "khoa": ky,
             "the": {k: tm.chu(x, k) for k in ("tinh_cach", "xung_ho", "cau_cua_mieng", "dieu_khong_noi")}}
        return app.chot_loi_thoai([n], db.session.get(TongMon, 1), char, cv.vi_tri(char.level, realms)[0])[0]["loi"]

    def hien(row, thay_doi=()):
        st = row.state
        return {"id": row.id, "ten": TEN, "xong": row.xong, "ket_qua": None, "loi_ke": st["loi_ke"],
                "lua_chon": [] if row.xong else [{"ma": "tiep", "nhan": NUT}], "thay_doi": list(thay_doi)}

    def thuong(cfg, nhan):
        """Áp phần thưởng của hạng `nhan`, trả về danh sách dòng báo thay đổi."""
        t = cfg["thuong"][nhan]
        co = vp.load()[0]
        hu = [h for h in dbi.hieu_ung_thuong(t) if h["loai"] != "vat_pham" or h["ma"] in co]
        dong = app.ap_dung_hieu_ung(hu)
        tg = db.session.get(TienTrinhTheGioi, 1)
        if t.get("danh_tieng") and tg:
            tg.danh_tieng += t["danh_tieng"]
            dong.append(f"+{t['danh_tieng']} danh tiếng")
        return dong

    def chon(row, ma):
        """Chạy một vòng. Trả về dict hiển thị, hoặc None nếu lựa chọn không hợp lệ."""
        cfg = dbi.load()
        if ma != "tiep" or row.xong or not cfg:
            return None
        st, nd = copy.deepcopy(row.state), dbi.load_noi_dung()
        ta = nhan_vat()[0]

        def dau_ta(doi):
            lv = doi["level"]
            return combat.dau_tap(ta, stats, lv, cv.vi_tri(lv, realms)[0], [x["ti_le"] for x in roots["bac"]],
                                  doi["ten"], doi["he"], app.rng)[0]

        r = dbi.tien_vong(cfg, st, app.rng, dau_ta)
        bang = st["bang"]
        if r["loai"] == "bia":
            ra = [lay(nd, "bia_qua" if r["thang"] else "bia_rot")]
        else:
            doi = bang[r["doi_thu"]]
            truoc = loi_npc(doi["ma"], "dai_bi_truoc", st["ky"]) if doi["ma"] else None
            sau = loi_npc(doi["ma"], "dai_bi_ta_thang" if r["thang"] else "dai_bi_ta_thua", st["ky"]) if doi["ma"] else None
            ra = [x for x in (truoc, lay(nd, "thang" if r["thang"] else "thua", doi_thu=doi["ten"]), sau) if x]
        nhan = dbi.nhan_cua(st, st["ta"])
        thay_doi = []
        if r["xong"]:
            if nhan == "vo_dich":
                ra.append(lay(nd, "vo_dich"))
            ra.append(lay_hang(nd, nhan))
            thay_doi = [f"Hạng: {dbi.ten_hang(nhan)}"] + thuong(cfg, nhan)
            luu_ky(st["ky"], st["thang"], st, True)
            row.xong, row.ket_qua = True, nhan
        else:
            ra.append(lay(nd, "vong_2" if len(st["con"]) == cfg["so_nguoi"] // 2 else "vong_3"))
        st["loi_ke"] = ra
        row.state = st
        db.session.commit()
        return hien(row, thay_doi)

    app.kich_ban_rieng[MA] = (hien, chon)
    app.dai_bi_hap_thu = hap_thu
    app.dai_bi_xem = xem
