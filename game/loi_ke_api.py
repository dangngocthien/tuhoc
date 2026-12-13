"""Nhờ Gemini viết lại lời kể kết quả sự kiện. Thuần Python, không phụ thuộc Flask.

API chỉ DIỄN ĐẠT: code đã quyết định kết quả (thành công, thất bại, thưởng, phạt) trước khi gọi.
Mọi lỗi (tắt, thiếu key, mạng, quá giờ, hết hạn mức, kết quả không hợp lệ) đều trả None,
người gọi dùng lời kể viết sẵn. Game không bao giờ phụ thuộc vào API.
Con số chỉnh được nằm trong data/chi_so/loi_ke_api.json.
"""
import json
import logging
import re
import urllib.error
import urllib.request

from game import cau_hinh

log = logging.getLogger(__name__)

_CFG = cau_hinh.doc("loi_ke_api")
BAT = _CFG["bat"]
MODEL = _CFG["model"]
THOI_GIAN_CHO = _CFG["thoi_gian_cho_giay"]
SO_TU_TOI_DA = _CFG["so_tu_toi_da"]
TOKEN_TOI_DA = _CFG["token_toi_da"]
MUC_SUY_NGHI = _CFG["muc_suy_nghi"]
DOT_PHA = _CFG["dot_pha"]
CO_DUYEN = tuple(_CFG["co_duyen"])
LOI_THOAI = _CFG["loi_thoai"]
TRAN_LOI_THOAI = _CFG["loi_thoai_tran_ngay"]
SO_CAU_NHO = _CFG["loi_thoai_so_cau_nho"]

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def dung_cho(loai, cap=None):
    """Loại sự kiện này có dùng API không: loai là 'dot_pha' hoặc 'co_duyen' (kèm cap)."""
    if not BAT:
        return False
    return DOT_PHA if loai == "dot_pha" else loai == "co_duyen" and cap in CO_DUYEN


def dung_loi_thoai():
    """Lời thoại NPC cốt lõi có dùng API không (công tắc chung `bat` và `loi_thoai`)."""
    return BAT and LOI_THOAI


MOC_NPC = {"gap_lan_dau": "người chơi vừa gặp ngươi lần đầu", "sau_thang_chuc": "người chơi vừa thăng chức trong tông môn",
           "sau_dot_pha": "người chơi vừa đột phá lên cảnh giới mới",
           "dai_bi_truoc": "ngươi sắp đối đầu người chơi trên lôi đài Tông Môn Đại Bỉ",
           "dai_bi_ta_thang": "ngươi vừa bị người chơi đánh bại trên lôi đài Tông Môn Đại Bỉ",
           "dai_bi_ta_thua": "ngươi vừa đánh bại người chơi trên lôi đài Tông Môn Đại Bỉ"}


def dung_prompt_npc(*, the, moc, mau, canh_gioi, chuc_vi, da_noi=()):
    """Trả về (chỉ dẫn hệ thống, nội dung hỏi) cho lời thoại một nhân vật cốt lõi. `the` là thẻ nhân vật."""
    gioi_han = int(SO_TU_TOI_DA * 0.8)
    he_thong = (
        "Ngươi đóng vai một nhân vật trong game tu tiên dạng chữ và nói với người chơi (gọi là \"ngươi\" hoặc theo cách xưng hô của nhân vật). "
        "Viết lại lời thoại mẫu bên dưới đúng tính cách và cách xưng hô của nhân vật, giữ nguyên ý chính và thái độ của lời mẫu, "
        "không thêm sự kiện, phần thưởng hay hình phạt mới. Tuyệt đối không nhắc đến hay bóc trần điều nhân vật giấu kín. "
        "Không viết chữ số, không tiêu đề, không danh sách, không ký hiệu định dạng, không mô tả hành động trong ngoặc. "
        f"Chỉ viết lời nhân vật nói, một đoạn liền, tối đa {gioi_han} từ, không giải thích gì thêm."
    )
    hoi = (
        f"Nhân vật: {the.get('ten', '')}, {the.get('chuc_danh', '')}\n"
        f"Tính cách: {the.get('tinh_cach', '')}\n"
        f"Cách xưng hô: {the.get('xung_ho', '')}\n"
        f"Câu cửa miệng: {the.get('cau_cua_mieng', '')}\n"
        f"Điều giấu kín (không được nói ra): {the.get('dieu_khong_noi', '')}\n"
        f"Hoàn cảnh: {MOC_NPC.get(moc, moc)}\n"
        f"Cảnh giới người chơi: {canh_gioi}\n"
        f"Chức vị người chơi: {chuc_vi}\n"
        f"Lời thoại mẫu (giữ ý, viết khác đi): {mau}"
    )
    if da_noi:
        hoi += "\nNhững câu ngươi đã nói gần đây (đừng lặp lại): " + " / ".join(da_noi)
    return he_thong, hoi


def dung_prompt(*, su_kien, lua_chon, ket_qua, mau, canh_gioi, linh_can, cong_phap):
    """Trả về (chỉ dẫn hệ thống, nội dung hỏi)."""
    gioi_han = int(SO_TU_TOI_DA * 0.8)  # chừa chỗ vì model đếm từ không giống ta
    he_thong = (
        "Ngươi là người kể chuyện cho một game tu tiên dạng chữ. Hãy viết lại lời kể kết quả bên dưới "
        "bằng văn phong tiên hiệp cổ điển, xưng người chơi là \"ngươi\". "
        "Giữ đúng kết quả đã cho, không đổi thành công thành thất bại hay ngược lại, không bịa thêm phần thưởng hay hình phạt. "
        "Không viết chữ số, không tiêu đề, không danh sách, không ký hiệu định dạng. "
        f"Chỉ viết một đoạn văn liền, tối đa {gioi_han} từ, không giải thích gì thêm."
    )
    hoi = (
        f"Cảnh giới hiện tại: {canh_gioi}\n"
        f"Linh căn: {linh_can}\n"
        f"Công pháp đang tu: {cong_phap}\n"
        f"Sự kiện: {su_kien}\n"
        f"Lựa chọn của ngươi: {lua_chon}\n"
        f"Kết quả (không được đổi): {ket_qua}\n"
        f"Lời kể mẫu (chỉ để bắt giọng văn, hãy viết khác đi): {mau}"
    )
    return he_thong, hoi


def hop_le(chu, toi_da=SO_TU_TOI_DA):
    """Lời kể chấp nhận được: không rỗng, không chữ số (tránh con số lệch kết quả thật), không định dạng, không quá dài."""
    return bool(chu) and not re.search(r"\d|[*#`]", chu) and len(chu.split()) <= toi_da


def _goi(body, khoa, thoi_gian):
    """Gửi một yêu cầu generateContent, trả về JSON phản hồi. Key đặt trong header, không đưa vào URL."""
    yeu_cau = urllib.request.Request(
        URL.format(model=MODEL), data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": khoa})
    with urllib.request.urlopen(yeu_cau, timeout=thoi_gian) as r:
        return json.loads(r.read().decode("utf-8"))


def _lay_chu(phan_hoi):
    """Chữ trong phản hồi, hoặc None nếu bị cắt giữa chừng hay bị chặn (finishReason khác STOP)."""
    ung_vien = phan_hoi["candidates"][0]
    if ung_vien.get("finishReason") != "STOP":
        return None
    return "".join(p.get("text", "") for p in ung_vien["content"]["parts"] if not p.get("thought")).strip()


def _sinh(khoa, he_thong, hoi):
    """Gọi API một lần, trả về chữ hợp lệ hoặc None (lỗi, bị cắt, có chữ số hay ký hiệu)."""
    cau_hinh_sinh = {"maxOutputTokens": TOKEN_TOI_DA}
    if MUC_SUY_NGHI:
        cau_hinh_sinh["thinkingConfig"] = {"thinkingLevel": MUC_SUY_NGHI}
    body = {"systemInstruction": {"parts": [{"text": he_thong}]},
            "contents": [{"role": "user", "parts": [{"text": hoi}]}],
            "generationConfig": cau_hinh_sinh}
    try:
        chu = _lay_chu(_goi(body, khoa, THOI_GIAN_CHO))
    except urllib.error.HTTPError as e:  # không ghi key, chỉ ghi mã lỗi và lời báo của Google
        log.warning("loi_ke_api: HTTP %s %s", e.code, e.read()[:300].decode("utf-8", "replace"))
        return None
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:  # mạng, quá giờ, JSON hỏng, thiếu trường
        log.warning("loi_ke_api: %s: %s", type(e).__name__, e)
        return None
    if chu is None or not hop_le(chu):
        log.warning("loi_ke_api: bỏ kết quả (bị cắt, bị chặn hoặc không hợp lệ)")
        return None
    return chu


def viet(khoa, **ngu_canh):
    """Lời kể do API viết, hoặc None (khi đó dùng lời kể viết sẵn). Các tham số xem `dung_prompt`."""
    if not khoa:
        return None
    return _sinh(khoa, *dung_prompt(**ngu_canh))


def viet_npc(khoa, **ngu_canh):
    """Lời thoại NPC do API viết, hoặc None (dùng lời viết sẵn). Các tham số xem `dung_prompt_npc`."""
    if not khoa:
        return None
    return _sinh(khoa, *dung_prompt_npc(**ngu_canh))
