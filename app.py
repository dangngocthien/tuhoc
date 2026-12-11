"""Web tự học tu tiên.

Trang học ("/") chỉ quản lý việc cần làm, không biết gì về trò chơi.
Trang tu tiên ("/tu-tien") đọc các việc đã xong và đổi chúng thành linh lực.
"""
from datetime import datetime

from flask import Flask, abort, render_template, request

import config
from game import chi_so, cultivation as cv, linh_can as lc
from game import cong_phap as cph
from models import Character, CongPhapSoHuu, HoSo, Task, db

DO_KHO = {1: "Nhẹ", 2: "Vừa", 3: "Khá", 4: "Khó", 5: "Rất khó"}
LOI_FORM = "Hãy nhập tên việc và chọn độ khó."


def create_app(database_uri=None, thu_muc_cong_phap=cph.THU_MUC):
    app = Flask(__name__)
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

    def tu_tien_context(flash=None, animar=False, hieu_ung=""):
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        ds, loi = cph.load_cong_phap(thu_muc_cong_phap)
        i, tang = cv.vi_tri(char.level, realms)
        can = cv.tu_vi_can(char.level, realms)
        goc = viec_cho_hap_thu()[1]
        hs_can, hs_cp = he_so(char, ho_so, ds)
        so_huu = {x.ma for x in CongPhapSoHuu.query.all()}
        nhom = []
        for thu_tu, pham in enumerate(cph.PHAM):
            tat_ca = [m for m in ds.values() if m["pham"] == pham]
            hop = [m for m in tat_ca if cph.hop_he(m, ho_so.linh_can)]
            nhom.append({
                "pham": pham,
                "canh_gioi": cph.PHAM[pham]["canh_gioi"],
                "du": i >= [r["name"] for r in realms].index(cph.PHAM[pham]["canh_gioi"]),
                "muc": hop,
                "khac_he": len(tat_ca) - len(hop),
                "mo": thu_tu == min(i, len(cph.PHAM) - 1),
            })
        return {
            "canh_gioi": realms[i]["name"],
            "tang": tang,
            "tu_vi": char.tu_vi,
            "tu_vi_can": can,
            "phan_tram": min(100, round(char.tu_vi * 100 / can)),
            "dot_pha": realms[i + 1]["name"] if cv.cho_dot_pha(char.level, char.tu_vi, realms) else None,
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
            "nhom": nhom,
            "co_cong_phap": bool(ds),
            "so_loi": len(loi),
            "ten_chi_so": {c["ma"]: c["ten"] for c in stats["chi_so"]},
            "ten_phai": cph.PHAI,
            "flash": flash or [],
            "animar": animar,
            "hieu_ung": hieu_ung,
        }

    def render_tu_tien(**kwargs):
        return render_template("_tu_tien_main.html", **tu_tien_context(**kwargs))

    def bao(text, **kwargs):
        return render_tu_tien(flash=[("note", text)], **kwargs)

    @app.get("/tu-tien")
    def tu_tien():
        return render_template("tu_tien.html", **tu_tien_context())

    @app.post("/tu-tien/hap-thu")
    def hap_thu():
        viec, goc = viec_cho_hap_thu()
        if not goc:
            return bao("Chưa có linh lực mới để hấp thụ.")
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        nhan = cv.linh_luc_nhan(goc, *he_so(char, ho_so, cph.load_cong_phap(thu_muc_cong_phap)[0]))
        char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, nhan, realms)
        diem = sum(t.difficulty for t in viec)
        ho_so.linh_thach += diem
        ho_so.thang_tu_luyen += diem
        for t in viec:
            t.absorbed = True
        db.session.commit()

        flash = [("gain", f"Bế quan {diem} tháng: +{nhan} linh lực, +{diem} linh thạch")]
        if len_tang:
            ten, tang = cv.ten_canh_gioi(char.level, realms)
            flash.append(("up", f"Tiến cảnh! Bạn đạt {ten} tầng {tang}."))
        return render_tu_tien(flash=flash, animar=True, hieu_ung="len_tang" if len_tang else "hap_thu")

    @app.post("/tu-tien/dot-pha")
    def dot_pha():
        char = db.session.get(Character, 1)
        if not cv.cho_dot_pha(char.level, char.tu_vi, realms):
            return bao("Chưa đủ tu vi để đột phá.")
        char.level, char.tu_vi = cv.dot_pha(char.level, char.tu_vi, realms)
        db.session.commit()
        ten, _ = cv.ten_canh_gioi(char.level, realms)
        return render_tu_tien(flash=[("up", f"Đột phá thành công! Bạn bước vào {ten}.")],
                              animar=True, hieu_ung="dot_pha")

    @app.post("/tu-tien/linh-can/quay")
    def quay_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if ho_so.linh_can_cho:
            return bao("Hãy chọn nhận hoặc bỏ linh căn vừa quay trước.")
        lan_dau = ho_so.so_lan_quay == 0
        if not lan_dau:
            if ho_so.linh_thach < roots["gia_quay"]:
                return bao("Không đủ linh thạch để quay.")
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
        return render_tu_tien(flash=flash, hieu_ung=f"ra{ket_qua['sao']}")

    @app.post("/tu-tien/linh-can/chon")
    def chon_linh_can():
        ho_so = db.session.get(HoSo, 1)
        if not ho_so.linh_can_cho:
            return bao("Không có linh căn nào đang chờ.")
        nhan = request.form.get("nhan")
        if nhan not in ("0", "1"):
            return bao("Lựa chọn không hợp lệ.")
        if nhan == "1":
            ho_so.linh_can = ho_so.linh_can_cho
        ho_so.linh_can_cho = None
        db.session.commit()
        return bao("Đã đổi linh căn." if nhan == "1" else "Đã giữ linh căn cũ.")

    @app.post("/tu-tien/cong-phap/<ma>/<viec>")
    def cong_phap(ma, viec):
        if viec not in ("mua", "tu"):
            abort(404)
        cp = cph.load_cong_phap(thu_muc_cong_phap)[0].get(ma)
        if cp is None:
            abort(404)
        char = db.session.get(Character, 1)
        ho_so = db.session.get(HoSo, 1)
        if not cph.hop_he(cp, ho_so.linh_can):
            return bao("Khác hệ linh căn nên không tu được.")
        if not cph.du_canh_gioi(cp, cv.vi_tri(char.level, realms)[0], realms):
            return bao(f"Cần đạt {cp['yeu_cau_canh_gioi']} mới tu được.")
        da_co = db.session.get(CongPhapSoHuu, ma) is not None
        if viec == "mua":
            if da_co:
                return bao("Bạn đã có công pháp này.")
            if ho_so.linh_thach < cp["gia"]:
                return bao("Không đủ linh thạch.")
            ho_so.linh_thach -= int(cp["gia"])
            db.session.add(CongPhapSoHuu(ma=ma))
            db.session.commit()
            return bao(f"Đã lĩnh ngộ {cp['ten']}.", hieu_ung="mua")
        if not da_co:
            return bao("Bạn chưa có công pháp này.")
        ho_so.cong_phap_dang_tu = ma
        db.session.commit()
        return bao(f"Bắt đầu tu luyện {cp['ten']}.", hieu_ung="mua")

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
