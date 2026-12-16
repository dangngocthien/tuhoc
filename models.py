from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    difficulty = db.Column(db.Integer, nullable=False, default=1)  # 1-5
    done = db.Column(db.Boolean, nullable=False, default=False)
    absorbed = db.Column(db.Boolean, nullable=False, default=False)  # linh lực của việc này đã được hấp thụ ở trang tu tiên chưa
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    completed_at = db.Column(db.DateTime)


class Character(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.Integer, nullable=False, default=1)  # tầng tính từ 1, xuyên suốt các cảnh giới
    tu_vi = db.Column(db.Integer, nullable=False, default=0)  # tu vi đã tích lũy trong tầng hiện tại


# Giai đoạn 2 để dữ liệu mới ở bảng riêng, nên không phải DROP bảng cũ.

class HoSo(db.Model):
    """Một dòng duy nhất (id=1), đi kèm Character."""
    id = db.Column(db.Integer, primary_key=True)
    linh_thach = db.Column(db.Integer, nullable=False, default=0)
    thang_tu_luyen = db.Column(db.Integer, nullable=False, default=0)  # 1 điểm độ khó = 1 tháng
    linh_can = db.Column(db.JSON(none_as_null=True))      # linh căn đang dùng
    linh_can_cho = db.Column(db.JSON(none_as_null=True))  # vừa quay, chờ nhận / bỏ
    so_lan_quay = db.Column(db.Integer, nullable=False, default=0)
    cong_phap_dang_tu = db.Column(db.String(60))


class CongPhapSoHuu(db.Model):
    ma = db.Column(db.String(60), primary_key=True)


class VatPhamSoHuu(db.Model):
    """Pháp bảo và phù đang có. deo = đang đeo / mang theo."""
    ma = db.Column(db.String(60), primary_key=True)
    so_luong = db.Column(db.Integer, nullable=False, default=1)
    deo = db.Column(db.Boolean, nullable=False, default=False)


class ChienDau(db.Model):
    """Một dòng duy nhất (id=1): lượt lịch luyện và dưỡng thương."""
    id = db.Column(db.Integer, primary_key=True)
    luot = db.Column(db.Integer, nullable=False, default=0)
    thang_du = db.Column(db.Integer, nullable=False, default=0)
    duong_thuong = db.Column(db.Integer, nullable=False, default=0)  # số tháng còn phải tu luyện
    so_tran = db.Column(db.Integer, nullable=False, default=0)


class TranPhap(db.Model):
    """Một dòng duy nhất (id=1): trận pháp đang chạy ở Động Phủ. ma rỗng = chưa có trận."""
    id = db.Column(db.Integer, primary_key=True)
    ma = db.Column(db.String(60))
    thang_con = db.Column(db.Integer, nullable=False, default=0)  # số tháng tu luyện còn lại của trận


class KeThu(db.Model):
    """Địch từng đánh bại người chơi. Linh căn (bac) cố định, không quay lại."""
    id = db.Column(db.Integer, primary_key=True)
    ten = db.Column(db.String(100), nullable=False)
    he = db.Column(db.String(10), nullable=False)
    level = db.Column(db.Integer, nullable=False)
    bac = db.Column(db.Integer, nullable=False)
    thang = db.Column(db.Integer, nullable=False)  # tháng tu luyện lúc kết thù


class TienTrinhSuKien(db.Model):
    """Một dòng duy nhất (id=1): đếm tháng tới sự kiện, sự kiện đang chờ, cơ duyên đã lấy, bảo hiểm đột phá."""
    id = db.Column(db.Integer, primary_key=True)
    thang_du = db.Column(db.Integer, nullable=False, default=0)  # tháng tu luyện chưa đổi thành sự kiện
    cho = db.Column(db.JSON(none_as_null=True))                  # sự kiện đang chờ chọn
    da_lay = db.Column(db.JSON, default=list)                    # mã Đại/Thiên cơ duyên đã lấy (không gặp lại)
    bao_hiem = db.Column(db.Integer, nullable=False, default=0)  # % cộng thêm cho lần đột phá sau


class LoiThoaiNpc(db.Model):
    """Lời thoại NPC cốt lõi đã chốt cho một mốc (kể cả khi API lỗi, cau rỗng). Dòng ma_npc="*", moc="dot_pha" đánh dấu vừa đột phá đại cảnh giới."""
    id = db.Column(db.Integer, primary_key=True)
    ma_npc = db.Column(db.String(60), nullable=False)
    moc = db.Column(db.String(20), nullable=False)   # gap_lan_dau, sau_thang_chuc, sau_dot_pha, dai_bi_truoc, dai_bi_ta_thang, dai_bi_ta_thua (khoa = số kỳ)
    khoa = db.Column(db.Integer, nullable=False, default=0)  # bậc chức vị (sau_thang_chuc) hoặc cảnh giới (sau_dot_pha)
    cau = db.Column(db.Text, nullable=False, default="")     # lời do API viết; rỗng thì dùng lời viết sẵn
    ngay = db.Column(db.String(10))                  # ngày đã gọi API (YYYY-MM-DD); rỗng nếu chưa gọi
    da_xem = db.Column(db.Boolean, nullable=False, default=False)  # chỉ dùng cho sau_dot_pha
    __table_args__ = (db.UniqueConstraint("ma_npc", "moc", "khoa"),)


class TongMon(db.Model):
    """Một dòng duy nhất (id=1): chức vị, cống hiến, lượt tông môn, khảo hạch đang mở."""
    id = db.Column(db.Integer, primary_key=True)
    chuc_vi = db.Column(db.String(20), nullable=False, default="tap_dich")
    cong_hien_tich_luy = db.Column(db.Integer, nullable=False, default=0)  # ngưỡng thăng chức, không bị trừ
    cong_hien_kha_dung = db.Column(db.Integer, nullable=False, default=0)  # để đổi đồ (Bảo Khố, giai đoạn sau)
    luot = db.Column(db.Integer, nullable=False, default=0)
    thang_du = db.Column(db.Integer, nullable=False, default=0)
    dan_du = db.Column(db.Integer, nullable=False, default=0)              # tháng tích lũy tới lần phát đan
    khao_hach = db.Column(db.JSON(none_as_null=True))                      # {"ma": bậc đang thi, "buoc": thứ tự}


class TienTrinhTheGioi(db.Model):
    """Một dòng duy nhất (id=1): danh tiếng, địch đã thắng, cơ duyên cấp cao đã lấy."""
    id = db.Column(db.Integer, primary_key=True)
    danh_tieng = db.Column(db.Integer, nullable=False, default=0)
    da_thang = db.Column(db.JSON, nullable=False, default=dict)  # {tên địch: số lần thắng}
    da_lay = db.Column(db.JSON, nullable=False, default=list)    # mã Đại/Thiên đã lấy


class TienTrinhChanTruyen(db.Model):
    """Một dòng duy nhất (id=1): pháp bảo bản mệnh và Trấn Tông Chi Bảo đang mượn."""
    id = db.Column(db.Integer, primary_key=True)
    ban_menh = db.Column(db.String(60), nullable=True)           # mã pháp bảo đã nhận chủ, chọn một lần
    muon = db.Column(db.String(60), nullable=True)               # mã Trấn Tông Chi Bảo đang mượn
    thang_het_muon = db.Column(db.Integer, nullable=False, default=0)  # hết hạn khi tháng tu luyện đạt số này


def ghi_thang(ten):
    """Ghi thêm một lần thắng địch `ten` (chưa commit)."""
    tg = db.session.get(TienTrinhTheGioi, 1)
    tg.da_thang = {**tg.da_thang, ten: tg.da_thang.get(ten, 0) + 1}


class ChoDiaDiem(db.Model):
    """Địa điểm vừa thất bại: ẩn khỏi bản đồ cho tới tháng tu luyện `thang_hien_lai`."""
    ma = db.Column(db.String(60), primary_key=True)     # mã địa điểm (dai_01...)
    thang_hien_lai = db.Column(db.Integer, nullable=False)


class CongBiCanh(db.Model):
    """Cổng bí cảnh đang mở trên bản đồ. Vào hoặc hết hạn thì xóa."""
    id = db.Column(db.Integer, primary_key=True)
    ma = db.Column(db.String(60), nullable=False)       # mã kịch bản
    thang_het = db.Column(db.Integer, nullable=False)   # tháng tu luyện mà cổng đóng


class KichBanDangChay(db.Model):
    """Mỗi lần chạy một kịch bản (khảo hạch, bí cảnh...) là một dòng; đóng trang rồi vào lại vẫn tiếp tục đúng nút."""
    id = db.Column(db.Integer, primary_key=True)
    ma = db.Column(db.String(60), nullable=False)       # mã kịch bản (tên tệp)
    state = db.Column(db.JSON, nullable=False)          # trạng thái engine: nút, cờ, thương, bước
    xong = db.Column(db.Boolean, nullable=False, default=False)
    ket_qua = db.Column(db.String(60))                  # tên kết quả ở nút ket_thuc


class DaiBiKy(db.Model):
    """Một kỳ Tông Môn Đại Bỉ đã có kết quả (lịch sử). `xep_hang`: danh sách {ten, level, he, la_ta, hang}."""
    id = db.Column(db.Integer, primary_key=True)
    ky = db.Column(db.Integer, nullable=False, unique=True)   # số thứ tự kỳ = tháng tu luyện // chu kỳ
    thang = db.Column(db.Integer, nullable=False)              # tháng tu luyện lúc diễn ra
    tham_gia = db.Column(db.Boolean, nullable=False, default=False)
    xep_hang = db.Column(db.JSON, nullable=False, default=list)


class ChamMat(db.Model):
    """Tối đa một dòng (id=1): đối thủ đang chạm mặt ở Lịch Luyện, lưu lại để tải trang không bốc lại được."""
    id = db.Column(db.Integer, primary_key=True)
    vung = db.Column(db.String(20), nullable=False)
    hang = db.Column(db.String(20), nullable=False)
    ke_thu_id = db.Column(db.Integer)
    ten = db.Column(db.String(120), nullable=False)
    he = db.Column(db.String(20), nullable=False)
    level = db.Column(db.Integer, nullable=False)
    bac = db.Column(db.Integer, nullable=False)
    seed = db.Column(db.Integer, nullable=False)
    da_do = db.Column(db.Boolean, nullable=False, default=False)
