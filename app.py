"""Web tự học tu tiên.

Trang học ("/") chỉ quản lý việc cần làm, không biết gì về trò chơi.
Trang tu tiên ("/tu-tien") đọc các việc đã xong và đổi chúng thành linh lực.
"""
from datetime import datetime

from flask import Flask, render_template, request

import config
from game import cultivation as cv
from models import Character, Task, db

DO_KHO = {1: "Nhẹ", 2: "Vừa", 3: "Khá", 4: "Khó", 5: "Rất khó"}
LOI_FORM = "Hãy nhập tên việc và chọn độ khó."


def create_app(database_uri=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri or config.database_uri()
    db.init_app(app)
    realms = cv.load_realms()

    with app.app_context():
        db.create_all()
        if db.session.get(Character, 1) is None:
            db.session.add(Character(id=1))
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

    def tu_tien_context(flash=None, animar=False):
        char = db.session.get(Character, 1)
        ten, tang = cv.ten_canh_gioi(char.level, realms)
        can = cv.tu_vi_can(char.level)
        return {
            "canh_gioi": ten,
            "tang": tang,
            "tu_vi": char.tu_vi,
            "tu_vi_can": can,
            "phan_tram": min(100, round(char.tu_vi * 100 / can)),
            "cho_hap_thu": viec_cho_hap_thu()[1],
            "flash": flash or [],
            "animar": animar,
        }

    def render_tu_tien(**kwargs):
        return render_template("_tu_tien_main.html", **tu_tien_context(**kwargs))

    @app.get("/tu-tien")
    def tu_tien():
        return render_template("tu_tien.html", **tu_tien_context())

    @app.post("/tu-tien/hap-thu")
    def hap_thu():
        viec, nhan = viec_cho_hap_thu()
        if not nhan:
            return render_tu_tien(flash=[("note", "Chưa có linh lực mới để hấp thụ.")])
        char = db.session.get(Character, 1)
        char.level, char.tu_vi, len_tang = cv.cong_tu_vi(char.level, char.tu_vi, nhan, realms)
        for t in viec:
            t.absorbed = True
        db.session.commit()

        flash = [("gain", f"+{nhan} linh lực")]
        if len_tang:
            ten, tang = cv.ten_canh_gioi(char.level, realms)
            flash.append(("up", f"Đột phá! Bạn đạt {ten} tầng {tang}."))
        return render_tu_tien(flash=flash, animar=True)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
