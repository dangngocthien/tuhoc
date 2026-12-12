import json
import shutil

import pytest

from game import cau_hinh as ch


def sao_chep(tmp_path):
    shutil.copytree(ch.THU_MUC_CHI_SO, tmp_path / "cs", ignore=shutil.ignore_patterns("*.md"))
    return tmp_path / "cs"


def sua(thu_muc, ten, ham):
    p = thu_muc / f"{ten}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    ham(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def test_chi_so_that_hop_le():
    assert ch.kiem_tra_tat_ca() == []


def test_doc_sai_thi_bao_ro_file_va_cho_sai(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "su_kien", lambda d: d["cap"]["dai"].update(ti_le_lay_phan_tram=150))
    with pytest.raises(ch.LoiChiSo) as e:
        ch.doc("su_kien", thu_muc)
    assert "su_kien.json" in str(e.value) and "cap.dai.ti_le_lay_phan_tram" in str(e.value)


def test_cap_phai_cong_du_100_va_dung_thu_tu(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "su_kien", lambda d: d["cap"]["tieu"].update(ti_le_roi_phan_tram=50))
    assert any("phải bằng 100" in x for x in ch.kiem_tra_tat_ca(thu_muc))
    sua(thu_muc, "su_kien", lambda d: d.update(cap=dict(reversed(list(d["cap"].items())))))
    assert any("theo thứ tự" in x for x in ch.kiem_tra_tat_ca(thu_muc))


def test_thieu_khoa_va_json_hong(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "tu_luyen", lambda d: d.pop("he_so_tieu_canh"))
    (thu_muc / "dot_pha.json").write_text("{hỏng", encoding="utf-8")
    (thu_muc / "linh_can.json").unlink()
    loi = "\n".join(ch.kiem_tra_tat_ca(thu_muc))
    assert "tu_luyen.json: tu_luyen: thiếu he_so_tieu_canh" in loi
    assert "dot_pha.json: JSON hỏng" in loi and "linh_can.json: không đọc được" in loi


def test_phai_khop_giua_cac_file(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "dot_pha", lambda d: d["ti_le_phan_tram"].pop())
    sua(thu_muc, "cong_phap", lambda d: d["pham"]["Phàm"].update(canh_gioi="Không Có"))
    loi = "\n".join(ch.kiem_tra_tat_ca(thu_muc))
    assert "ti_le_phan_tram có 7 số" in loi and "'Không Có' không có trong canh_gioi.json" in loi


def test_linh_can_ti_le_cong_du_100(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "linh_can", lambda d: d["bac"][0].update(ti_le=10))
    assert any("phải bằng 100" in x for x in ch.kiem_tra_tat_ca(thu_muc))


def test_duong_thuong_va_ti_le_roi_sai_thi_bao(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "chien_dau", lambda d: d["duong_thuong"].update(toi_thieu=9))
    sua(thu_muc, "vat_pham", lambda d: d.update(roi_ra_dan_phan_tram=60, roi_ra_tran_phap_phan_tram=30))
    loi = "\n".join(ch.kiem_tra_tat_ca(thu_muc))
    assert "toi_thieu ≤ co_ban ≤ toi_da" in loi
    assert "tổng pháp bảo + đan + trận pháp" in loi


def test_pham_roi_toi_da_phai_la_pham_hop_le(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "vat_pham", lambda d: d.update(pham_roi_toi_da="Thiên"))
    assert any("pham_roi_toi_da" in x for x in ch.kiem_tra_tat_ca(thu_muc))


def test_dan_dia_phai_chua_khoi_hoan_toan(tmp_path):
    thu_muc = sao_chep(tmp_path)
    sua(thu_muc, "vat_pham", lambda d: d["dan_giam_thang"].__setitem__(3, 5))
    assert any("chữa khỏi hoàn toàn" in x for x in ch.kiem_tra_tat_ca(thu_muc))
