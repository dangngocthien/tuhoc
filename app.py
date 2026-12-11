"""Web tự học tu tiên.

Trang học ("/") chỉ quản lý việc cần làm, không biết gì về trò chơi.
Trang tu tiên ("/tu-tien") đọc các việc đã xong và đổi chúng thành linh lực.
"""
import random
from datetime import datetime

from flask import Flask, abort, render_template, request

import config
from game import chi_so, cultivation as cv, linh_can as lc
from game import combat, cong_phap as cph, su_kien as sk
from models import ChienDau, Character, CongPhapSoHuu, HoSo, Task, TienTrinhSuKien, db

DO_KHO = {1: "Nhẹ", 2: "Vừa", 3: "Khá", 4: "Khó", 5: "Rất khó"}
LOI_FORM = "Hãy nhập tên việc và chọn độ khó."


def create_app(database_uri=None, thu_muc_cong_phap=cph.THU_MUC, thu_muc_su_kien=sk.THU_MUC, rng=None):
    app = Flask(__name__)
    app.rng = rng = rng or random.Random()
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri or config.database_uri()
    db.init_app(app)
    realms = cv.load_realms()
    roots = lc.load_roots()
    stats = chi_so.load_stats()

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
        "phuong_thi": ("Phường Thị", "/tu-tien/phuong-thi"),
        "lich_luyen": ("Lịch Luyện", "/tu-tien/lich-luyen"),
    }
    KY = ["sơ kỳ", "trung kỳ", "hậu kỳ"]

    def nhan_vat():
        char, ho_so = db.session.get(Character, 1), db.session.get(HoSo, 1)
        cp = cong_phap_hieu_luc(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0])
        i = cv.vi_tri(char.level, realms)[0]
        ta = {c["ma"]: c["gia_tri"] for c in chi_so.bang_chi_so(stats, char.level, i, ho_so.linh_can, cp)}
        ta["he"] = cp["he"] if cp else "Vô"
        return ta, i

    def dich_cua(cr, ky, hang):
        so_tran = db.session.get(ChienDau, 1).so_tran
        return combat.tao_dich(stats, realms, cr, ky, hang, f"{cr}-{ky}-{hang['ma']}-{so_tran}")

    def lich_luyen_context():
        ta, i = nhan_vat()
        khu = {f"{c}-{k}": f"{realms[c]['name']} {KY[k]}" for c in range(i + 1) for k in range(3)}
        chon = request.args.get("khu")
        if chon not in khu:
            chon = f"{i}-0"
        cr, ky = map(int, chon.split("-"))
        dich = []
        for h in combat.CD["hang"]:
            d = dich_cua(cr, ky, h)
            dich.append({**d, "ma": h["ma"], "hang": h["ten"], "ti_le": combat.ti_le_thang(ta, d)})
        return {"khu": [{"ma": m, "ten": t} for m, t in khu.items()], "chon": chon, "cr": cr, "ky": ky,
                "dich": dich, "toi_da": combat.CD["luot_toi_da"], "thang_moi_luot": combat.CD["thang_moi_luot"]}

    def tu_tien_context(trang="dong_phu", flash=None, animar=False, hieu_ung="", ket_qua=None):
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        ds, loi = cph.load_cong_phap(thu_muc_cong_phap)
        i, tang = cv.vi_tri(char.level, realms)
        can = cv.tu_vi_can(char.level, realms)
        goc = viec_cho_hap_thu()[1]
        hs_can, hs_cp = he_so(char, ho_so, ds)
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

        return {
            "trang": trang,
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
            "cho_hap_thu": cv.linh_luc_nhan(goc, hs_can, hs_cp),
            "he_so_linh_can": hs_can,
            "he_so_cong_phap": hs_cp,
            "ho_so": ho_so,
            "nam": ho_so.thang_tu_luyen // 12,
            "thang": ho_so.thang_tu_luyen % 12,
            "gia_quay": roots["gia_quay"],
            "bac": roots["bac"],
            "chi_so": chi_so.bang_chi_so(stats, char.level, i, ho_so.linh_can,
                                         cong_phap_hieu_luc(char, ho_so, ds)),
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

    def phat_sinh(tien):
        """Đủ tháng và chưa có sự kiện nào đang chờ thì sinh sự kiện mới."""
        if tien.cho is None and tien.thang_du >= sk.THANG_MOI_SU_KIEN:
            tien.thang_du -= sk.THANG_MOI_SU_KIEN
            tien.cho = sk.chon_su_kien(sk.load_su_kien(thu_muc_su_kien)[0], tien.da_lay or [], rng)

    @app.post("/tu-tien/hap-thu")
    def hap_thu():
        viec, goc = viec_cho_hap_thu()
        if not goc:
            return bao("dong_phu", "Chưa có linh lực mới để hấp thụ.")
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        nhan = cv.linh_luc_nhan(goc, *he_so(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0]))
        char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, nhan, realms)
        diem = sum(t.difficulty for t in viec)
        ho_so.linh_thach += diem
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
        db.session.commit()

        flash = [("gain", f"Bế quan {diem} tháng: +{nhan} linh lực, +{diem} linh thạch")]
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
        if sk.thu_dot_pha(char.level, realms, tien.bao_hiem, rng):
            char.level, char.tu_vi = cv.dot_pha(char.level, char.tu_vi, realms)
            tien.bao_hiem = 0
            db.session.commit()
            ten, _ = cv.ten_canh_gioi(char.level, realms)
            kq = {"tieu_de": f"Đột phá {dich} thành công", "text": sk.loi_ke_dot_pha(data, dich, True), "thay_doi": []}
            return render_tu_tien("dong_phu", flash=[("up", f"Đột phá thành công! Bạn bước vào {ten}.")],
                                  animar=True, hieu_ung="dot_pha", ket_qua=kq)
        mat = min(char.tu_vi, sk.tu_vi_mat_khi_truot(char.level, realms))
        char.tu_vi -= mat
        tien.bao_hiem += sk.BAO_HIEM
        db.session.commit()
        kq = {"tieu_de": f"Đột phá {dich} thất bại", "text": sk.loi_ke_dot_pha(data, dich, False),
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
        len_tang = 0
        if kq["d_tu_vi"] > 0:
            char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, kq["d_tu_vi"], realms)
        else:
            char.tu_vi = max(0, char.tu_vi + kq["d_tu_vi"])
        ho_so.linh_thach = max(0, ho_so.linh_thach + kq["d_linh_thach"])
        if kq["bien_mat"]:
            tien.da_lay = (tien.da_lay or []) + [tien.cho["ma"]]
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

    @app.post("/tu-tien/lich-luyen/danh/<int:cr>/<int:ky>/<ma>")
    def danh(cr, ky, ma):
        ta, i = nhan_vat()
        hang = next((h for h in combat.CD["hang"] if h["ma"] == ma), None)
        if hang is None or cr > i or ky > 2:
            abort(404)
        cd = db.session.get(ChienDau, 1)
        if cd.duong_thuong:
            return bao("lich_luyen", "Đang dưỡng thương.")
        if not cd.luot:
            return bao("lich_luyen", "Chưa có lượt, hãy tu luyện thêm.")
        d = dich_cua(cr, ky, hang)
        thang = combat.danh(ta, d, rng)
        cd.luot -= 1
        cd.so_tran += 1
        if thang:
            thuong = rng.randint(*hang["linh_thach"]) * (cr + 1)
            db.session.get(HoSo, 1).linh_thach += thuong
            text = f"Thắng {d['ten']}: +{thuong} linh thạch. "
        else:
            cd.duong_thuong = combat.CD["thang_duong_thuong"]
            text = f"Thua {d['ten']}. "
        db.session.commit()
        return bao("lich_luyen", text + combat.loi_ke(thang, rng))

    @app.post("/tu-tien/linh-can/quay")
    def quay_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if ho_so.linh_can_cho:
            return bao("linh_can", "Hãy chọn nhận hoặc bỏ linh căn vừa quay trước.")
        lan_dau = ho_so.so_lan_quay == 0
        if not lan_dau:
            if ho_so.linh_thach < roots["gia_quay"]:
                return bao("linh_can", "Không đủ linh thạch để quay.")
            ho_so.linh_thach -= roots["gia_quay"]
        ket_qua = lc.quay(roots)
        ho_so.so_lan_quay += 1
        # Lần đầu chưa có gì để giữ nên nhận luôn.
        if lan_dau:
            ho_so.linh_can = ket_qua
        else:
            ho_so.linh_can_cho = ket_qua
        db.session.commit()
        flash = [("gain", f"Thức tỉnh {ket_qua['ten']}: {', '.join(ket_qua['he'])}")] if lan_dau else []
        return render_tu_tien("linh_can", flash=flash, hieu_ung=f"ra{ket_qua['sao']}")

    @app.post("/tu-tien/linh-can/chon")
    def chon_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if not ho_so.linh_can_cho:
            return bao("linh_can", "Không có linh căn nào đang chờ.")
        nhan = request.form.get("nhan")
        if nhan not in ("0", "1"):
            return bao("linh_can", "Lựa chọn không hợp lệ.")
        if nhan == "1":
            ho_so.linh_can = ho_so.linh_can_cho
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

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
