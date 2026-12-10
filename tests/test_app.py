import pytest

from app import create_app
from models import Character, Task, db


@pytest.fixture
def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    with app.test_client() as c:
        c.app = app
        yield c


def them(client, title="Học toán", difficulty=3):
    return client.post("/tasks", data={"title": title, "difficulty": str(difficulty)})


def lay_char(client):
    with client.app.app_context():
        c = db.session.get(Character, 1)
        return c.level, c.tu_vi


# ---------- Trang học ----------

def test_them_viec(client):
    assert "Học toán" in them(client).get_data(as_text=True)


def test_khong_them_viec_rong(client):
    html = them(client, title="  ").get_data(as_text=True)
    assert "Hãy nhập tên việc" in html
    with client.app.app_context():
        assert Task.query.count() == 0


def test_trang_hoc_khong_co_noi_dung_tro_choi(client):
    them(client)
    client.post("/tasks/1/done")
    html = client.get("/").get_data(as_text=True)
    for tu in ["Luyện Khí", "linh lực", "Tu vi", "tu vi"]:
        assert tu not in html


def test_trang_hoc_co_nut_la_truc_sang_trang_tu_tien(client):
    assert 'href="/tu-tien"' in client.get("/").get_data(as_text=True)


def test_hoan_thanh_viec_khong_doi_nhan_vat(client):
    them(client)
    client.post("/tasks/1/done")
    with client.app.app_context():
        assert db.session.get(Task, 1).done is True
    assert lay_char(client) == (1, 0)


def test_sua_viec_chua_xong(client):
    them(client)
    assert "Học toán" in client.get("/tasks/1/edit").get_data(as_text=True)
    html = client.post("/tasks/1", data={"title": "Học lý", "difficulty": "2"}).get_data(as_text=True)
    assert "Học lý" in html and "Học toán" not in html


def test_xoa_duoc_ca_viec_da_xong(client):
    them(client, "A")
    them(client, "B")
    client.post("/tasks/1/done")
    client.delete("/tasks/1")
    client.delete("/tasks/2")
    with client.app.app_context():
        assert Task.query.count() == 0


def test_viec_khong_ton_tai_tra_404(client):
    assert client.post("/tasks/99/done").status_code == 404


# ---------- Trang tu tiên ----------

def test_trang_tu_tien_hien_canh_gioi_va_khong_hien_ten_viec(client):
    them(client, "Học toán")
    html = client.get("/tu-tien").get_data(as_text=True)
    assert "Luyện Khí" in html and "Tầng 1" in html
    assert "Học toán" not in html


def test_hap_thu_cong_linh_luc_tu_viec_da_xong(client):
    them(client, difficulty=3)
    client.post("/tasks/1/done")
    assert "chờ hấp thụ" in client.get("/tu-tien").get_data(as_text=True)
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert "+30 linh lực" in html
    assert lay_char(client) == (1, 30)


def test_viec_chua_xong_khong_co_linh_luc(client):
    them(client, difficulty=5)
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert "Chưa có linh lực mới" in html
    assert lay_char(client) == (1, 0)


def test_hap_thu_hai_lan_khong_cong_doi(client):
    them(client, difficulty=3)
    client.post("/tasks/1/done")
    client.post("/tu-tien/hap-thu")
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert "Chưa có linh lực mới" in html
    assert lay_char(client) == (1, 30)


def test_xoa_viec_sau_khi_hap_thu_khong_mat_tu_vi(client):
    them(client, difficulty=3)
    client.post("/tasks/1/done")
    client.post("/tu-tien/hap-thu")
    client.delete("/tasks/1")
    assert lay_char(client) == (1, 30)


def test_dot_pha_khi_du_tu_vi(client):
    them(client, difficulty=5)
    them(client, difficulty=5)
    client.post("/tasks/1/done")
    client.post("/tasks/2/done")
    html = client.post("/tu-tien/hap-thu").get_data(as_text=True)
    assert "Đột phá" in html
    assert lay_char(client) == (2, 0)


def test_khong_co_tran_linh_luc(client):
    for _ in range(7):
        them(client, difficulty=5)
    for i in range(1, 8):
        client.post(f"/tasks/{i}/done")
    client.post("/tu-tien/hap-thu")
    # 350 linh lực: 100 lên tầng 2, 130 lên tầng 3, còn dư 120
    assert lay_char(client) == (3, 120)
