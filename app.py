"""Web tự học tu tiên.

Trang học ("/") chỉ quản lý việc cần làm, không biết gì về trò chơi.
Trang tu tiên ("/tu-tien") đọc các việc đã xong và đổi chúng thành linh lực.
"""
import mimetypes
import random
from datetime import datetime
from pathlib import Path

from flask import Flask, abort, render_template, request, url_for

import ban_do
import config
import dai_bi_chay
import kich_ban_chay
import the_gioi
from game import chi_so, cultivation as cv, linh_can as lc
from game import lich_luyen as ll
from game import chan_truyen as ct, combat, cong_phap as cph, kich_ban_nap as knap, loi_ke_api, su_kien as sk, the_gioi as tg, tong_mon as tm, vat_pham as vp
from models import (ghi_thang, ChamMat, ChienDau, Character, KeThu, KichBanDangChay, CongPhapSoHuu, HoSo, LoiThoaiNpc, Task, TienTrinhChanTruyen, TienTrinhSuKien, TienTrinhTheGioi, TongMon,
                    TranPhap, VatPhamSoHuu, db)

DO_KHO = {1: "Nhẹ", 2: "Vừa", 3: "Khá", 4: "Khó", 5: "Rất khó"}
LOI_FORM = "Hãy nhập tên việc và chọn độ khó."

# Windows có thể trả .js dưới dạng text/plain, khiến trình duyệt không nạp được module (static/pixelfx).
mimetypes.add_type("text/javascript", ".js")


def create_app(database_uri=None, thu_muc_cong_phap=cph.THU_MUC, thu_muc_su_kien=sk.THU_MUC, rng=None,
               thu_muc_tong_mon=tm.THU_MUC, thu_muc_kich_ban=(knap.THU_MUC_CAU_TRUC, knap.THU_MUC_NOI_DUNG)):
    app = Flask(__name__)
    app.rng = rng = rng or random.Random()
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri or config.database_uri()
    db.init_app(app)
    realms = cv.load_realms()
    roots = lc.load_roots()
    stats = chi_so.load_stats()
    tm.load()  # sai số liệu tông môn thì báo ngay lúc khởi động
    kich_ban_ds = knap.doc_tat_ca(*thu_muc_kich_ban, ma_vat_pham=set(vp.load()[0]))  # sai kịch bản thì báo ngay

    with app.app_context():
        db.create_all()
        if db.session.get(Character, 1) is None:
            db.session.add(Character(id=1))
        if db.session.get(HoSo, 1) is None:
            db.session.add(HoSo(id=1))
        if db.session.get(TienTrinhSuKien, 1) is None:
            db.session.add(TienTrinhSuKien(id=1))
        if db.session.get(ChienDau, 1) is None:
            db.session.add(ChienDau(id=1))
        if db.session.get(TranPhap, 1) is None:
            db.session.add(TranPhap(id=1))
        if db.session.get(TongMon, 1) is None:
            db.session.add(TongMon(id=1))
        if db.session.get(TienTrinhTheGioi, 1) is None:  # chuyển da_lay cũ sang tiến trình thế giới
            db.session.add(TienTrinhTheGioi(id=1, da_lay=db.session.get(TienTrinhSuKien, 1).da_lay or []))
        if db.session.get(TienTrinhChanTruyen, 1) is None:
            db.session.add(TienTrinhChanTruyen(id=1))
        db.session.commit()

    # ---------- Trang học ----------

    def hoc_context(flash=None):
        return {
            "viec": Task.query.filter_by(done=False).order_by(Task.id.desc()).all(),
            "xong": Task.query.filter_by(done=True).order_by(Task.completed_at.desc()).all(),
            "do_kho": DO_KHO,
            "flash": flash or [],
        }

    def render_hoc(**kwargs):
        return render_template("_hoc_main.html", **hoc_context(**kwargs))

    def doc_form():
        title = request.form.get("title", "").strip()[:200]
        try:
            difficulty = int(request.form.get("difficulty", ""))
        except ValueError:
            difficulty = 0
        if not title or difficulty not in DO_KHO:
            return None
        return title, difficulty

    @app.get("/")
    def hoc():
        return render_template("hoc.html", **hoc_context())

    @app.get("/main")
    def hoc_main():
        return render_hoc()

    @app.post("/tasks")
    def them_viec():
        form = doc_form()
        if form is None:
            return render_hoc(flash=[LOI_FORM])
        db.session.add(Task(title=form[0], difficulty=form[1]))
        db.session.commit()
        return render_hoc()

    @app.get("/tasks/<int:task_id>/edit")
    def sua_form(task_id):
        task = db.get_or_404(Task, task_id)
        return render_template("_hoc_edit.html", t=task, do_kho=DO_KHO)

    @app.post("/tasks/<int:task_id>")
    def sua_viec(task_id):
        task = db.get_or_404(Task, task_id)
        form = doc_form()
        if form is None:
            return render_hoc(flash=[LOI_FORM])
        if not task.done:
            task.title, task.difficulty = form
            db.session.commit()
        return render_hoc()

    @app.post("/tasks/<int:task_id>/done")
    def hoan_thanh(task_id):
        task = db.get_or_404(Task, task_id)
        if not task.done:
            task.done = True
            task.completed_at = datetime.now()
            db.session.commit()
        return render_hoc()

    @app.delete("/tasks/<int:task_id>")
    def xoa_viec(task_id):
        db.session.delete(db.get_or_404(Task, task_id))
        db.session.commit()
        return render_hoc()

    # ---------- Trang tu tiên ----------

    def viec_cho_hap_thu():
        viec = Task.query.filter(Task.done.is_(True), Task.absorbed.is_(False)).all()
        return viec, sum(cv.linh_luc_viec(t.difficulty) for t in viec)

    def cong_phap_hieu_luc(char, ho_so, ds):
        """Công pháp đang tu nếu còn hợp linh căn và đủ cảnh giới, không thì None."""
        cp = ds.get(ho_so.cong_phap_dang_tu)
        i = cv.vi_tri(char.level, realms)[0]
        if cp and cph.hop_he(cp, ho_so.linh_can) and cph.du_canh_gioi(cp, i, realms):
            return cp
        return None

    def he_so(char, ho_so, ds):
        cp = cong_phap_hieu_luc(char, ho_so, ds)
        can = ho_so.linh_can
        return (can["he_so"] if can else 1.0), (cp["he_so"] if cp else 1.0)

    TRANG = {  # mã trang -> (tên tab, đường dẫn)
        "dong_phu": ("Động Phủ", "/tu-tien"),
        "dao_than": ("Đạo Thân", "/tu-tien/dao-than"),
        "linh_can": ("Linh Căn", "/tu-tien/linh-can"),
        "cong_phap": ("Công Pháp", "/tu-tien/cong-phap"),
        "phuong_thi": ("Tiên Thành", "/tu-tien/phuong-thi"),
        "lich_luyen": ("Lịch Luyện", "/tu-tien/lich-luyen"),
        "kho_do": ("Kho Đồ", "/tu-tien/kho-do"),
        "cai_dat": ("Cài Đặt", "/tu-tien/cai-dat"),
        "ban_do": ("Bản Đồ", "/ban-do"),
    }
    KY = ["sơ kỳ", "trung kỳ", "hậu kỳ"]

    def kho():
        """(mọi vật phẩm, những món đang có theo mã, số mục lỗi)"""
        ds, loi = vp.load()
        return ds, {x.ma: x for x in VatPhamSoHuu.query.all() if x.ma in ds}, loi

    def dang_deo(ds, so, kieu):
        return [ds[ma] for ma, x in so.items() if x.deo and ds[ma]["kieu"] == kieu]

    def them_vat_pham(ma):
        x = db.session.get(VatPhamSoHuu, ma)
        if x:
            x.so_luong += 1
        else:
            db.session.add(VatPhamSoHuu(ma=ma, so_luong=1, deo=False))

    def tran_hieu_luc(ho_so, diem):
        """(dòng trận pháp, hệ số nhân linh lực hấp thụ `diem` tháng tu luyện)"""
        tran = db.session.get(TranPhap, 1)
        mon = kho()[0].get(tran.ma) if tran.ma else None
        return tran, vp.he_so_tran(mon, ho_so.linh_can, diem, tran.thang_con)

    def buff_deo(linh_can):
        ds, so, _ = kho()
        buff = vp.buff_phap_bao(dang_deo(ds, so, "phap_bao"), linh_can)
        cfg = tg.load()
        cfg = cfg.get("chan_truyen") if cfg else None
        if not cfg:
            return buff
        tien, canh = db.session.get(TienTrinhChanTruyen, 1), cv.vi_tri(db.session.get(Character, 1).level, realms)[0]
        thang = db.session.get(HoSo, 1).thang_tu_luyen
        them = []
        if tien.ban_menh in ds:
            them.append(ct.buff_ban_menh(ds[tien.ban_menh], cfg, canh))
        if tien.muon in ds and ct.thang_con(tien.thang_het_muon, thang):
            them.append(vp.buff_phap_bao([ds[tien.muon]], linh_can))
        return ct.gop(buff, *them)

    def nhan_vat():
        char, ho_so = db.session.get(Character, 1), db.session.get(HoSo, 1)
        cp = cong_phap_hieu_luc(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0])
        i = cv.vi_tri(char.level, realms)[0]
        ta = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(
            stats, char.level, i, ho_so.linh_can, cp, buff_deo(ho_so.linh_can))}
        ta["he"] = cp["he"] if cp else "Vô"
        return ta, i

    def ten_tu_vi(level):
        ten, tang = cv.ten_canh_gioi(level, realms)
        return f"{ten} tầng {tang}"

    def viet_loi_ke(loai, mau, cap=None, **ket_qua):
        """Lời kể do API viết lại từ kết quả đã tính; tắt, lỗi hay không hợp lệ thì trả lại bản viết sẵn `mau`."""
        if not (loi_ke_api.dung_cho(loai, cap) and config.gemini_api_key()):
            return mau
        char, ho_so = db.session.get(Character, 1), db.session.get(HoSo, 1)
        can = ho_so.linh_can
        cp = cong_phap_hieu_luc(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0])
        return loi_ke_api.viet(
            config.gemini_api_key(), mau=mau, canh_gioi=ten_tu_vi(char.level),
            linh_can=f"{can['ten']} ({', '.join(can['he'])})" if can else "chưa có",
            cong_phap=cp["ten"] if cp else "chưa tu công pháp nào", **ket_qua) or mau

    def dich_cu(k):
        level = combat.level_ke_thu(k.level, k.bac, db.session.get(HoSo, 1).thang_tu_luyen - k.thang,
                                    sum(r["tang"] for r in realms))
        r = random.Random(f"{k.id}-{db.session.get(ChienDau, 1).so_tran}")
        return combat.tao_dich(stats, level, cv.vi_tri(level, realms)[0], k.bac,
                               {"ten": k.ten, "he": k.he}, r)

    def lich_luyen_context():
        cm = db.session.get(ChamMat, 1)
        gap = None
        if cm:
            ta_level = db.session.get(Character, 1).level
            gap = {"vung": cm.vung, "ten_vung": ll.VUNG[cm.vung]["ten"], "da_do": cm.da_do,
                   "dau_hieu": ll.dau_hieu(cm.level - ta_level, cm.seed), "quen": cm.ke_thu_id is not None}
            if cm.da_do:
                gap["he"] = cm.he
                lo = max(0, cm.level - cm.seed % 3)
                gap["tu_vi"] = f"{ten_tu_vi(lo)} đến {ten_tu_vi(min(sum(r['tang'] for r in realms) - 1, lo + 2))}"
        return {"vung": ll.VUNG, "gap": gap,
                "toi_da": combat.CD["luot_toi_da"], "thang_moi_luot": combat.CD["thang_moi_luot"]}

    def tu_tien_context(trang="dong_phu", flash=None, animar=False, hieu_ung="", ket_qua=None, ket_tran=None,
                        ban_do=None, noi_mac_dinh=None, tran_dau=None):
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        ds, loi = cph.load_cong_phap(thu_muc_cong_phap)
        i, tang = cv.vi_tri(char.level, realms)
        can = cv.tu_vi_can(char.level, realms)
        goc = viec_cho_hap_thu()[1]
        hs_can, hs_cp = he_so(char, ho_so, ds)
        tran, hs_tran = tran_hieu_luc(ho_so, goc // cv.LINH_LUC_MOI_DO_KHO)
        so_huu = {x.ma for x in CongPhapSoHuu.query.all()}
        tien = db.session.get(TienTrinhSuKien, 1)
        cho_dot_pha = cv.cho_dot_pha(char.level, char.tu_vi, realms)
        su_kien_hien = sk.mo_ta(sk.load_su_kien(thu_muc_su_kien)[0], tien.cho) if tien.cho else None
        ten_realm = [r["name"] for r in realms]

        # Bộ lọc của Phường Thị: phẩm và hệ ("hop" = hợp linh căn, "tat_ca", hoặc tên hệ).
        cac_pham = list(cph.PHAM)
        pham = request.args.get("pham")
        if pham not in cac_pham:
            pham = cac_pham[min(i, len(cac_pham) - 1)]
        loc = request.args.get("he")
        if loc not in cph.HE and loc != "tat_ca":
            loc = "hop"
        hang = [m for m in ds.values() if m["pham"] == pham and (
            loc == "tat_ca" or m["he"] == loc or (loc == "hop" and cph.hop_he(m, ho_so.linh_can)))]

        vat_pham, kho_do, loi_vp = kho()
        loai = request.args.get("loai")
        if loai not in vp.LOAI or (trang == "phuong_thi" and loai in ("phu", "dan_duoc")):
            loai = "cong_phap"
        hang_vp = [m for m in vat_pham.values() if m["kieu"] == loai and m["pham"] == pham and (
            loai in ("phu", "dan_duoc") or loc == "tat_ca" or m["he"] == loc or (loc == "hop" and cph.hop_he(m, ho_so.linh_can)))]

        return {
            "vat_pham": vat_pham,
            "ban_do": bo_sung_ban_do(ban_do or ban_do_context()) if trang == "ban_do" else None,
            "he_so_noi_o": linh_khi(),
            "khao_hach_mo": bool(tm.load() and db.session.get(TongMon, 1).khao_hach),
            "kich_ban_id": getattr(KichBanDangChay.query.filter_by(xong=False).order_by(KichBanDangChay.id).first(), "id", ""),
            "loai_loc": loai,
            "hang_vp": hang_vp,
            "kho_do": kho_do,
            "loi_vat_pham": loi_vp,
            "so_o": vp.SO_O,
            "khong_ban": vp.KHONG_BAN,
            "phu_mang": next(iter(dang_deo(vat_pham, kho_do, "phu")), None),
            "tran_dang": vat_pham.get(tran.ma) if tran.ma else None,
            "tran_thang_con": tran.thang_con,
            "he_so_tran": hs_tran,
            "trang": trang,
            "ket_tran": ket_tran,
            "cd": db.session.get(ChienDau, 1),
            "ll": lich_luyen_context() if trang == "lich_luyen" else None,
            "cac_trang": TRANG,
            "canh_gioi": ten_realm[i],
            "tang": tang,
            "tu_vi": char.tu_vi,
            "tu_vi_can": can,
            "phan_tram": min(100, round(char.tu_vi * 100 / can)),
            "dot_pha": ten_realm[i + 1] if cho_dot_pha else None,
            "ti_le_dot_pha": sk.ti_le_dot_pha(char.level, realms, tien.bao_hiem) if cho_dot_pha else None,
            "su_kien_hien": su_kien_hien,
            "ket_qua": ket_qua,
            "cho_hap_thu": cv.linh_luc_nhan(goc, hs_can, hs_cp * hs_tran * linh_khi()),
            "he_so_linh_can": hs_can,
            "he_so_cong_phap": hs_cp,
            "ho_so": ho_so,
            "nam": ho_so.thang_tu_luyen // 12,
            "thang": ho_so.thang_tu_luyen % 12,
            "gia_quay": roots["gia_quay"],
            "bac": roots["bac"],
            "chi_so": chi_so.bang_chi_so(stats, char.level, i, ho_so.linh_can,
                                         cong_phap_hieu_luc(char, ho_so, ds), buff_deo(ho_so.linh_can)),
            "dang_tu": ds.get(ho_so.cong_phap_dang_tu),
            "dang_hieu_luc": cong_phap_hieu_luc(char, ho_so, ds) is not None,
            "so_huu": so_huu,
            "da_co": [m for m in ds.values() if m["ma"] in so_huu],
            "hop_he": {m["ma"] for m in ds.values() if cph.hop_he(m, ho_so.linh_can)},
            "du": {p: i >= ten_realm.index(v["canh_gioi"]) for p, v in cph.PHAM.items()},
            "cac_pham": cac_pham,
            "pham_loc": pham,
            "he_loc": loc,
            "cac_he": cph.HE,
            "hang": hang,
            "ma_pham": {"Phàm": "pham", "Hoàng": "hoang", "Huyền": "huyen", "Địa": "dia"},
            "co_cong_phap": bool(ds),
            "so_loi": len(loi),
            "ten_chi_so": {c["ma"]: c["ten"] for c in stats["chi_so"]},
            "ten_phai": cph.PHAI,
            "flash": flash or [],
            "animar": animar,
            "hieu_ung": hieu_ung,
            "tran_dau": tran_dau,  # nhật ký trận để phát lại
        }

    def render_tu_tien(trang="dong_phu", **kwargs):
        return render_template("_tu_tien_main.html", **tu_tien_context(trang, **kwargs))

    def bao(trang, text, **kwargs):
        return render_tu_tien(trang, flash=[("note", text)], **kwargs)

    def mo_trang(trang):
        # Bấm tab (HTMX) thì chỉ trả phần ruột, mở thẳng đường dẫn thì trả cả trang.
        if request.headers.get("HX-Request") and not request.headers.get("HX-History-Restore-Request"):
            return render_tu_tien(trang)
        return render_template("tu_tien.html", **tu_tien_context(trang))

    for ma_trang, (_, duong_dan) in TRANG.items():
        app.add_url_rule(duong_dan, f"trang_{ma_trang}" if ma_trang != "dong_phu" else "tu_tien",
                         lambda t=ma_trang: mo_trang(t))
    # Mỗi địa điểm của bản đồ có đường dẫn riêng (/ban-do/phuong-thi) để nút Back chạy đúng.
    app.add_url_rule("/ban-do/<slug>", "ban_do_noi", lambda slug: mo_trang("ban_do"))

    def phat_sinh(tien):
        """Đủ tháng và chưa có sự kiện nào đang chờ thì sinh sự kiện mới."""
        if tien.cho is None and tien.thang_du >= sk.THANG_MOI_SU_KIEN:
            tien.thang_du -= sk.THANG_MOI_SU_KIEN
            tien.cho = sk.chon_su_kien(sk.load_su_kien(thu_muc_su_kien)[0],
                                       db.session.get(TienTrinhTheGioi, 1).da_lay, rng)

    @app.post("/tu-tien/hap-thu")
    def hap_thu():
        viec, goc = viec_cho_hap_thu()
        if not goc:
            return bao("dong_phu", "Chưa có linh lực mới để hấp thụ.")
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        diem = sum(t.difficulty for t in viec)
        hs_can, hs_cp = he_so(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0])
        tran, hs_tran = tran_hieu_luc(ho_so, diem)
        nhan = cv.linh_luc_nhan(goc, hs_can, hs_cp * hs_tran * linh_khi())
        char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, nhan, realms)
        het_han = False
        if tran.ma:  # trận pháp tính hạn theo tháng tu luyện
            tran.thang_con = max(0, tran.thang_con - diem)
            het_han = not tran.thang_con
            if het_han:
                tran.ma = None
        ho_so.linh_thach += diem
        thang_truoc = ho_so.thang_tu_luyen
        ho_so.thang_tu_luyen += diem
        for t in viec:
            t.absorbed = True
        tien = db.session.get(TienTrinhSuKien, 1)
        tien.thang_du += diem
        phat_sinh(tien)
        cd = db.session.get(ChienDau, 1)
        them, cd.thang_du = divmod(cd.thang_du + diem, combat.CD["thang_moi_luot"])
        cd.luot = min(combat.CD["luot_toi_da"], cd.luot + them)
        cd.duong_thuong = max(0, cd.duong_thuong - diem)
        tin_tong_mon = tong_mon_hap_thu(diem, thang_truoc, ho_so, them_vat_pham)
        db.session.commit()

        flash = [("gain", f"Bế quan {diem} tháng: +{nhan} linh lực, +{diem} linh thạch")] + tin_tong_mon
        if het_han:
            flash.append(("note", "Trận pháp đã hết hạn."))
        if len_tang:
            ten, tang = cv.ten_canh_gioi(char.level, realms)
            flash.append(("up", f"Tiến cảnh! Bạn đạt {ten} tầng {tang}."))
        return render_tu_tien("dong_phu", flash=flash, animar=True, hieu_ung="len_tang" if len_tang else "hap_thu")

    @app.post("/tu-tien/dot-pha")
    def dot_pha():
        char = db.session.get(Character, 1)
        if not cv.cho_dot_pha(char.level, char.tu_vi, realms):
            return bao("dong_phu", "Chưa đủ tu vi để đột phá.")
        tien = db.session.get(TienTrinhSuKien, 1)
        data = sk.load_su_kien(thu_muc_su_kien)[0]
        dich = realms[cv.vi_tri(char.level, realms)[0] + 1]["name"]
        thanh_cong = sk.thu_dot_pha(char.level, realms, tien.bao_hiem, rng)
        text = viet_loi_ke("dot_pha", sk.loi_ke_dot_pha(data, dich, thanh_cong), su_kien=f"Đột phá lên {dich}",
                          lua_chon="Bắt đầu đột phá", ket_qua="đột phá thành công, bước vào cảnh giới mới" if thanh_cong
                          else "đột phá thất bại, bị phản phệ, chưa thể bước vào cảnh giới mới nhưng có thể thử lại")
        if thanh_cong:
            char.level, char.tu_vi = cv.dot_pha(char.level, char.tu_vi, realms)
            tien.bao_hiem = 0
            db.session.add(LoiThoaiNpc(ma_npc="*", moc="dot_pha", khoa=cv.vi_tri(char.level, realms)[0], da_xem=True))  # NPC sẽ nói lời sau đột phá khi gặp
            db.session.commit()
            ten, _ = cv.ten_canh_gioi(char.level, realms)
            kq = {"tieu_de": f"Đột phá {dich} thành công", "text": text, "thay_doi": []}
            return render_tu_tien("dong_phu", flash=[("up", f"Đột phá thành công! Bạn bước vào {ten}.")],
                                  animar=True, hieu_ung="dot_pha", ket_qua=kq)
        mat = min(char.tu_vi, sk.tu_vi_mat_khi_truot(char.level, realms))
        char.tu_vi -= mat
        tien.bao_hiem += sk.BAO_HIEM
        db.session.commit()
        kq = {"tieu_de": f"Đột phá {dich} thất bại", "text": text,
              "thay_doi": [f"-{mat} tu vi", f"lần sau +{tien.bao_hiem}% tỉ lệ"]}
        return render_tu_tien("dong_phu", animar=True, ket_qua=kq)

    @app.post("/tu-tien/su-kien/chon")
    def chon_su_kien():
        tien = db.session.get(TienTrinhSuKien, 1)
        if not tien.cho:
            return bao("dong_phu", "Không có sự kiện nào đang chờ.")
        data = sk.load_su_kien(thu_muc_su_kien)[0]
        if sk.tim(data, tien.cho) is None:  # nội dung đã bị xóa hay đổi mã
            tien.cho = None
            db.session.commit()
            return bao("dong_phu", "Sự kiện này không còn nữa.")
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        kq = sk.giai_quyet(data, tien.cho, request.form.get("chon", ""), char.level, char.tu_vi,
                           ho_so.linh_thach, realms, rng)
        if kq is None:
            return bao("dong_phu", "Lựa chọn không hợp lệ.")
        if tien.cho["loai"] == "co_duyen" and kq["thanh_cong"] is not None:  # rời đi thì không có gì để kể thêm
            mo = sk.mo_ta(data, tien.cho)
            kq["text"] = viet_loi_ke(
                "co_duyen", kq["text"], cap=tien.cho["cap"], su_kien=f"{mo['ten']}. {mo['noi_dung']}",
                lua_chon="xông thẳng vào" if request.form.get("chon") == "xong" else "cẩn thận dò đường",
                ket_qua="lấy được cơ duyên, được thưởng" if kq["thanh_cong"] else "thất bại, chịu tổn thất")
        len_tang = 0
        if kq["d_tu_vi"] > 0:
            char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, kq["d_tu_vi"], realms)
        else:
            char.tu_vi = max(0, char.tu_vi + kq["d_tu_vi"])
        ho_so.linh_thach = max(0, ho_so.linh_thach + kq["d_linh_thach"])
        if kq["bien_mat"]:
            the = db.session.get(TienTrinhTheGioi, 1)
            the.da_lay = the.da_lay + [tien.cho["ma"]]
        tien.cho = None
        phat_sinh(tien)
        db.session.commit()
        thay_doi = [f"{kq[k]:+d} {ten}" for k, ten in (("d_tu_vi", "tu vi"), ("d_linh_thach", "linh thạch")) if kq[k]]
        flash = []
        if len_tang:
            ten, tang = cv.ten_canh_gioi(char.level, realms)
            flash.append(("up", f"Tiến cảnh! Bạn đạt {ten} tầng {tang}."))
        hieu_ung = "len_tang" if len_tang else ("co_duyen" if kq["thanh_cong"] else "")
        return render_tu_tien("dong_phu", flash=flash, animar=bool(kq["d_tu_vi"]), hieu_ung=hieu_ung,
                              ket_qua={"tieu_de": "Kết quả", "text": kq["text"], "thay_doi": thay_doi})

    def vao_tran(d, ke_thu, hang, vung):
        ta = nhan_vat()[0]
        cd = db.session.get(ChienDau, 1)  # lượt đã trừ lúc xuất phát
        ds, so, _ = kho()
        phu = next(iter(dang_deo(ds, so, "phu")), None)
        ta = vp.ap_phu(ta, phu)
        nhat_ky = []
        thang = combat.danh(ta, d, rng, nhat_ky)
        cd.so_tran += 1
        ho_so = db.session.get(HoSo, 1)
        phong_do = "sung mãn" if d["phong_do"] > 1.1 else "sa sút" if d["phong_do"] < 0.95 else "bình thường"
        dong = [f"{d['ten']} · {ten_tu_vi(d['level'])}",
                f"{roots['bac'][d['bac']]['ten']} · phong độ {phong_do}"]
        if d["at_chu_bai"]:
            dong.append("Đối thủ đã tung át chủ bài!")
        if phu:  # phù dùng một lần, thắng thua đều mất
            x = so[phu["ma"]]
            x.so_luong -= 1
            if x.so_luong <= 0:
                db.session.delete(x)
                db.session.flush()  # để món rơi cùng mã được thêm lại đúng
            dong.append(f"Đã dùng {phu['ten']}.")
        if thang:
            tang = cv.vi_tri(d["level"], realms)
            thuong = round((2 + rng.randint(*combat.CD["linh_thach_moi_tang"]) * tang[1])
                           * (tang[0] + 1) * combat.CD["linh_can_dich"][d["bac"]]["he_so"])
            thuong = round(thuong * (1 + ta.get("tu_bao", 0) / 100))
            ho_so.linh_thach += thuong
            dong.append(f"+{thuong} linh thạch")
            mon = vp.roi(ds, hang, tang[0], rng)
            if mon and mon["kieu"] == "phap_bao" and db.session.get(VatPhamSoHuu, mon["ma"]):
                ho_so.linh_thach += mon["gia"] // 2
                dong.append(f"Nhặt được {mon['ten']} đã có, đổi thành {mon['gia'] // 2} linh thạch.")
            elif mon:
                them_vat_pham(mon["ma"])
                dong.append(f"Chiến lợi phẩm: {mon['ten']} ({mon['pham']} phẩm)")
            ghi_thang(d["ten"])
            if ke_thu:
                db.session.delete(ke_thu)
                dong.append("Ân oán đã dứt.")
        elif ta.get("ho_menh"):
            dong.append("Phù hộ mệnh phát sáng, ngươi thoát thân, không bị thương và không kết thù.")
        else:
            chenh = d["level"] - db.session.get(Character, 1).level
            cd.duong_thuong = round(combat.thang_duong_thuong(chenh) * (1 - ta.get("don_than", 0) / 100))
            dong.append(f"Dưỡng thương: cần tu luyện thêm {cd.duong_thuong} tháng.")
            if (not ke_thu and KeThu.query.count() < combat.CD["ke_thu_toi_da"]
                    and not KeThu.query.filter_by(ten=d["ten"]).first()):
                db.session.add(KeThu(ten=d["ten"], he=d["he"], level=d["level"], bac=d["bac"],
                                     thang=ho_so.thang_tu_luyen))
                dong.append(f"{d['ten']} đã trở thành kẻ thù cũ của ngươi.")
        db.session.commit()
        tin = "\n".join([combat.loi_ke(thang, rng), *dong])
        hinh = ll.sprite(d["ten"], Path(app.static_folder) / "hinh" / "khung_dau")
        tran = {"thang": thang, "tin": tin, "nhat_ky": nhat_ky,
                "nen": url_for("static", filename=f"hinh/canh/{vung}.webp"), "toi": 0.15, "san": 188,
                "ta": {"ten": "Ngươi", "he": ta["he"], "hinh": url_for("static", filename="hinh/khung_dau/ta.png")},
                "dich": {"ten": d["ten"], "he": d["he"], "cong_phap": "",
                         "hinh": url_for("static", filename=f"hinh/khung_dau/{hinh}")}}
        return render_tu_tien("lich_luyen", tran_dau=tran)

    def danh_cham_mat(cm, he_so_cong=1):
        d = combat.tao_dich(stats, cm.level, cv.vi_tri(cm.level, realms)[0], cm.bac,
                            {"ten": cm.ten, "he": cm.he}, random.Random(cm.seed))
        d["cong"] *= he_so_cong
        ke_thu = db.session.get(KeThu, cm.ke_thu_id) if cm.ke_thu_id is not None else None
        hang = cm.hang
        db.session.delete(cm)
        return vao_tran(d, ke_thu, hang, cm.vung)

    @app.post("/tu-tien/lich-luyen/xuat-phat/<vung>")
    def xuat_phat(vung):
        if vung not in ll.VUNG:
            abort(404)
        cd = db.session.get(ChienDau, 1)
        if db.session.get(ChamMat, 1):
            return render_tu_tien("lich_luyen")
        if cd.duong_thuong:
            return bao("lich_luyen", "Đang dưỡng thương.")
        if not cd.luot:
            return bao("lich_luyen", "Chưa có lượt, hãy tu luyện thêm.")
        cd.luot -= 1
        ke_thu = KeThu.query.all()
        if ke_thu and rng.random() < ll.GAP_KE_THU:
            k = rng.choice(ke_thu)
            d = dich_cu(k)
            moi = dict(ke_thu_id=k.id, ten=k.ten, he=k.he, level=d["level"], bac=k.bac, hang="manh")
        else:
            level, hang = ll.boc(vung, db.session.get(Character, 1).level,
                                 sum(r["tang"] for r in realms) - 1, rng)
            goc = combat.chon_ten(realms, cv.vi_tri(level, realms)[0], hang, rng, {k.ten for k in ke_thu})
            moi = dict(ten=goc["ten"], he=goc["he"], level=level, hang=hang,
                       bac=combat.quay_linh_can([b["ti_le"] for b in roots["bac"]], rng))
        db.session.add(ChamMat(id=1, vung=vung, seed=rng.randrange(1 << 30), **moi))
        db.session.commit()
        return render_tu_tien("lich_luyen")

    @app.post("/tu-tien/lich-luyen/<any('danh', 'do-xet', 'rut-lui'):viec>")
    def cham_mat(viec):
        cm = db.session.get(ChamMat, 1)
        if not cm:
            return render_tu_tien("lich_luyen")
        if viec == "danh":
            return danh_cham_mat(cm)
        if viec == "do-xet":
            if cm.da_do:
                return render_tu_tien("lich_luyen")
            if rng.random() < ll.BI_PHAT_HIEN:
                return danh_cham_mat(cm, ll.RA_TAY_TRUOC)
            cm.da_do = True
            db.session.commit()
            return render_tu_tien("lich_luyen")
        if rng.random() >= ll.ti_le_thoat(cm.level - db.session.get(Character, 1).level):
            return danh_cham_mat(cm)
        db.session.delete(cm)
        db.session.commit()
        return bao("lich_luyen", "Ngươi lặng lẽ rút lui, thoát được.")

    @app.post("/tu-tien/linh-can/quay")
    def quay_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if ho_so.linh_can_cho:
            return bao("linh_can", "Hãy chọn nhận hoặc bỏ linh căn vừa quay trước.")
        so = request.form.get("so", "1")
        if so not in ("1", "10"):
            return bao("linh_can", "Số lượt quay không hợp lệ.")
        so = int(so)
        lan_dau = ho_so.so_lan_quay == 0
        if lan_dau and so > 1:
            return bao("linh_can", "Hãy thức tỉnh linh căn lần đầu trước.")
        if not lan_dau:
            if ho_so.linh_thach < roots["gia_quay"] * so:
                return bao("linh_can", "Không đủ linh thạch để quay.")
            ho_so.linh_thach -= roots["gia_quay"] * so
        ds_quay = [lc.quay(roots) for _ in range(so)]
        ket_qua = ds_quay[0]
        ho_so.so_lan_quay += so
        # Lần đầu chưa có gì để giữ nên nhận luôn. Quay 10 thì lưu cả danh sách để chọn 1.
        if lan_dau:
            ho_so.linh_can = ket_qua
        else:
            ho_so.linh_can_cho = ds_quay if so > 1 else ket_qua
        db.session.commit()
        flash = [("gain", f"Thức tỉnh {ket_qua['ten']}: {', '.join(ket_qua['he'])}")] if lan_dau else []
        return render_tu_tien("linh_can", flash=flash, hieu_ung=f"ra{max(k['sao'] for k in ds_quay)}")

    @app.post("/tu-tien/linh-can/chon")
    def chon_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if not ho_so.linh_can_cho:
            return bao("linh_can", "Không có linh căn nào đang chờ.")
        nhan = request.form.get("nhan")
        if nhan not in ("0", "1"):
            return bao("linh_can", "Lựa chọn không hợp lệ.")
        if nhan == "1":
            chon = ho_so.linh_can_cho
            if isinstance(chon, list):
                vi_tri = request.form.get("vi_tri", type=int)
                if vi_tri is None or not 0 <= vi_tri < len(chon):
                    return bao("linh_can", "Hãy chọn một linh căn.")
                chon = chon[vi_tri]
            ho_so.linh_can = chon
        ho_so.linh_can_cho = None
        db.session.commit()
        return bao("linh_can", "Đã đổi linh căn." if nhan == "1" else "Đã giữ linh căn cũ.")

    @app.post("/tu-tien/cong-phap/<ma>/<viec>")
    def cong_phap(ma, viec):
        if viec not in ("mua", "tu"):
            abort(404)
        cp = cph.load_cong_phap(thu_muc_cong_phap)[0].get(ma)
        if cp is None:
            abort(404)
        trang = "phuong_thi" if viec == "mua" else "cong_phap"
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        if not cph.hop_he(cp, ho_so.linh_can):
            return bao(trang, "Khác hệ linh căn nên không tu được.")
        if not cph.du_canh_gioi(cp, cv.vi_tri(char.level, realms)[0], realms):
            return bao(trang, f"Cần đạt {cp['yeu_cau_canh_gioi']} mới tu được.")
        da_co = db.session.get(CongPhapSoHuu, ma) is not None
        if viec == "mua":
            if da_co:
                return bao(trang, "Bạn đã có công pháp này.")
            if ho_so.linh_thach < cp["gia"]:
                return bao(trang, "Không đủ linh thạch.")
            ho_so.linh_thach -= int(cp["gia"])
            db.session.add(CongPhapSoHuu(ma=ma))
            db.session.commit()
            return bao(trang, f"Đã lĩnh ngộ {cp['ten']}.", hieu_ung="mua")
        if not da_co:
            return bao(trang, "Bạn chưa có công pháp này.")
        ho_so.cong_phap_dang_tu = ma
        db.session.commit()
        return bao(trang, f"Bắt đầu tu luyện {cp['ten']}.", hieu_ung="mua")

    @app.post("/tu-tien/vat-pham/<ma>/<viec>")
    def vat_pham(ma, viec):
        if viec not in ("mua", "deo", "thao"):
            abort(404)
        ds, so, _ = kho()
        m = ds.get(ma)
        if m is None:
            abort(404)
        if viec != "mua" and m["kieu"] in ("tran_phap", "dan_duoc"):
            abort(404)
        trang = "phuong_thi" if viec == "mua" else "kho_do"
        if viec == "mua" and request.args.get("tu") == "ban_do":
            trang = "ban_do"
        x = so.get(ma)
        if viec == "mua":
            ho_so = db.session.get(HoSo, 1)
            canh = cph.PHAM[m["pham"]]["canh_gioi"]
            i = cv.vi_tri(db.session.get(Character, 1).level, realms)[0]
            if m["pham"] == vp.KHONG_BAN:
                return bao(trang, "Địa phẩm không bán.")
            if not cph.du_canh_gioi({"yeu_cau_canh_gioi": canh}, i, realms):
                return bao(trang, f"Cần đạt {canh} mới mua được.")
            if x and m["kieu"] == "phap_bao":
                return bao(trang, "Bạn đã có món này.")
            if ho_so.linh_thach < m["gia"]:
                return bao(trang, "Không đủ linh thạch.")
            ho_so.linh_thach -= m["gia"]
            them_vat_pham(ma)
            db.session.commit()
            return bao(trang, f"Đã mua {m['ten']}.", hieu_ung="mua")
        if x is None:
            return bao(trang, "Bạn chưa có món này.")
        if viec == "deo" and ma == db.session.get(TienTrinhChanTruyen, 1).ban_menh:
            return bao(trang, "Món này đã nhận chủ làm bản mệnh, luôn có tác dụng, không cần đeo.")
        if viec == "deo" and not x.deo:
            cung = [so[k["ma"]] for k in dang_deo(ds, so, m["kieu"])]
            if len(cung) >= vp.SO_O[m["kieu"]]:
                if m["kieu"] == "phap_bao":
                    return bao(trang, f"Đã đeo đủ {vp.SO_O['phap_bao']} pháp bảo, hãy tháo bớt.")
                cung[0].deo = False  # chỉ một ô phù nên đổi luôn
        x.deo = viec == "deo"
        db.session.commit()
        return bao(trang, f"Đã {'trang bị' if x.deo else 'tháo'} {m['ten']}.")

    @app.post("/tu-tien/vat-pham/<ma>/dung")
    def dung_vat_pham(ma):
        """Đặt trận pháp ở Động Phủ hoặc uống đan dược chữa thương (mỗi lần dùng hết một món)."""
        ds, so, _ = kho()
        m = ds.get(ma)
        if m is None or m["kieu"] not in ("tran_phap", "dan_duoc"):
            abort(404)
        x = so.get(ma)
        if x is None:
            return bao("kho_do", "Bạn chưa có món này.")
        if m["kieu"] == "tran_phap":
            tran = db.session.get(TranPhap, 1)
            if tran.ma:
                return bao("kho_do", "Động Phủ đã có trận pháp đang chạy, hãy đợi hết hạn.")
            tran.ma, tran.thang_con = ma, m["thang"]
            text = f"Đã bố trí {m['ten']}, có hiệu lực {m['thang']} tháng tu luyện."
        else:
            cd = db.session.get(ChienDau, 1)
            if not cd.duong_thuong:
                return bao("kho_do", "Không có vết thương nào cần chữa.")
            cd.duong_thuong = max(0, cd.duong_thuong - m["giam_thang"])
            text = f"Đã dùng {m['ten']}. " + (f"Còn {cd.duong_thuong} tháng dưỡng thương." if cd.duong_thuong
                                              else "Vết thương đã lành hẳn.")
        x.so_luong -= 1
        if x.so_luong <= 0:
            db.session.delete(x)
        db.session.commit()
        return bao("kho_do", text)

    ban_do_context, linh_khi, tong_mon_hap_thu, khi_xong_kich_ban = ban_do.dang_ky(
        app, thu_muc_tong_mon, nhan_vat, kho, render_tu_tien, bao, realms, roots, stats, kich_ban_ds)

    bo_sung_ban_do, khi_xong_dia_diem, tang_goc = the_gioi.dang_ky(
        app, nhan_vat, kho, them_vat_pham, render_tu_tien, bao, realms, roots, stats,
        thu_muc_cong_phap, thu_muc_su_kien, kich_ban_ds, thu_muc_tong_mon)
    app.mo_kich_ban = kich_ban_chay.dang_ky(
        app, kich_ban_ds, nhan_vat, them_vat_pham, realms, roots, stats,
        lambda ma, kq: khi_xong_kich_ban(ma, kq) + khi_xong_dia_diem(ma, kq), tang_goc)
    dai_bi_chay.dang_ky(app, nhan_vat, realms, roots, stats)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
