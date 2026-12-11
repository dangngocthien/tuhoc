import random

from game import combat, vat_pham as vp
from tests.test_app import client  # noqa: F401
from tests.test_combat import nv


def test_noi_dung_hop_le():
    ds, loi = vp.load()
    assert loi == 0 and len(ds) == 100


def test_khac_he_con_mot_nua():
    mon = [{"he": "Kim", "buff": {"cong": 8}}, {"he": "Vô", "buff": {"cong": 4}}]
    assert vp.buff_phap_bao(mon, {"he": ["Kim"]}) == {"cong": 12}
    assert vp.buff_phap_bao(mon, {"he": ["Hỏa"]}) == {"cong": 8}


def test_phu_giup_thang_nhieu_hon():
    goc = combat.ti_le_thang(nv(), nv())
    for loai in ("tang_cong", "loi_kich", "ho_thuan", "hoi_xuan", "phan_chan"):
        assert combat.ti_le_thang(vp.ap_phu(nv(), {"loai": loai, "pham": "Địa"}), nv()) > goc, loai


def test_roi_do_theo_canh_gioi():
    ds, rng = vp.load()[0], random.Random(1)
    roi = [vp.roi(ds, "thu_linh", 1, rng) for _ in range(50)]
    assert {m["pham"] for m in roi if m} == {"Hoàng"}


def test_dia_pham_khong_ban(client):  # noqa: F811
    assert "không bán" in client.post("/tu-tien/vat-pham/pb_kim_dia/mua").get_data(as_text=True)
