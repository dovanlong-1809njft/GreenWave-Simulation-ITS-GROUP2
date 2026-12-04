"""Lưu/tải cấu hình kịch bản theo ký hiệu chuẩn ITS, không lưu phiên đang chạy."""
import json
from pathlib import Path
from config.settings import Settings, FLOW_RATES
from core.offset_calculator import calculate_offsets

SCENARIOS = ("BASELINE", "GREEN_WAVE")
MODES = ("SINGLE", "MULTI")

MODE_TO_VI = {"SINGLE": "MOT_XE", "MULTI": "NHIEU_XE"}
VI_TO_MODE = {v: k for k, v in MODE_TO_VI.items()}

SCENARIO_TO_VI = {"BASELINE": "DONG_PHA_BASELINE", "GREEN_WAVE": "LAN_SONG_XANH"}
VI_TO_SCENARIO = {v: k for k, v in SCENARIO_TO_VI.items()}

FLOW_TO_VI = {"LOW": "THAP", "MEDIUM": "TRUNG_BINH", "HIGH": "CAO"}
VI_TO_FLOW = {v: k for k, v in FLOW_TO_VI.items()}

SETTINGS_TO_ITS = {
    "distances": "L_khoang_cach_m",
    "design_speed": "V_thiet_ke_ms",
    "green": "G_xanh_s",
    "yellow": "Y_vang_s",
    "red": "R_do_s",
    "cycle": "C_chu_ky_s",
    "dt": "dt_s",
    "vehicle_length": "L_v_chieu_dai_xe_m",
    "safe_gap": "gap_an_toan_m",
    "duration": "T_mo_phong_s",
    "departure": "t_xuat_phat_s",
}
ITS_TO_SETTINGS = {v: k for k, v in SETTINGS_TO_ITS.items()}

# Tương thích ngược với khóa tiếng Việt cũ.
LEGACY_VI_TO_SETTINGS = {
    "khoang_cach_m": "distances",
    "van_toc_thiet_ke_ms": "design_speed",
    "den_xanh_s": "green",
    "den_vang_s": "yellow",
    "den_do_s": "red",
    "chu_ky_s": "cycle",
    "buoc_thoi_gian_dt_s": "dt",
    "chieu_dai_xe_m": "vehicle_length",
    "khoang_ho_an_toan_m": "safe_gap",
    "thoi_luong_mo_phong_s": "duration",
    "thoi_diem_xuat_phat_s": "departure",
}

def offsets(settings, scenario):
    if scenario not in SCENARIOS:
        raise ValueError("Tham số hoặc định dạng không hợp lệ")
    return (0.,) * 4 if scenario == "BASELINE" else calculate_offsets(settings)

# [VD-04] LƯU/TẢI KỊCH BẢN. Input: JSON/cấu hình; Output: cấu hình đã kiểm tra.
def save_scenario(path, engine):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = engine.settings.to_dict()
    cau_hinh = {SETTINGS_TO_ITS[k]: list(v) if k == "distances" else v for k, v in raw.items()}
    q_in = FLOW_RATES[engine.flow] if engine.mode == "MULTI" else None
    payload = {
        "phien_ban": 1,
        "cau_hinh": cau_hinh,
        "che_do": MODE_TO_VI[engine.mode],
        "phuong_an": SCENARIO_TO_VI[engine.scenario],
        "muc_luu_luong": FLOW_TO_VI[engine.flow],
        "q_in_xe_h": q_in,
        "Offset_ABCD_s": [sig.offset for sig in engine.signals],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

def load_scenario(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Tham số hoặc định dạng không hợp lệ")
    # Định dạng ITS mới (hoặc tiếng Việt trước đó).
    if "phien_ban" in data and "cau_hinh" in data:
        if data["phien_ban"] != 1 or not isinstance(data["cau_hinh"], dict):
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        allowed_keys = {"phien_ban", "cau_hinh", "che_do", "phuong_an", "muc_luu_luong", "luu_luong", "q_in_xe_h", "Offset_ABCD_s"}
        if not set(data).issubset(allowed_keys) or not {"che_do", "phuong_an"}.issubset(data):
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        flow_raw = data.get("muc_luu_luong", data.get("luu_luong"))
        if set(data["cau_hinh"]) == set(ITS_TO_SETTINGS):
            key_map = ITS_TO_SETTINGS
        elif set(data["cau_hinh"]) == set(LEGACY_VI_TO_SETTINGS):
            key_map = LEGACY_VI_TO_SETTINGS
        else:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        mode = VI_TO_MODE.get(data["che_do"])
        scenario = VI_TO_SCENARIO.get(data["phuong_an"])
        flow = VI_TO_FLOW.get(flow_raw)
        if mode not in MODES or scenario not in SCENARIOS or flow not in FLOW_RATES:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        raw = {key_map[k]: v for k, v in data["cau_hinh"].items()}
        raw["distances"] = tuple(raw["distances"])
        return Settings(**raw), mode, scenario, flow
    # Tương thích ngược với file JSON cấu trúc tiếng Anh cũ (version=1).
    if set(data) == {"version", "settings", "mode", "scenario", "flow"} and data["version"] == 1:
        if data["mode"] not in MODES or data["scenario"] not in SCENARIOS or data["flow"] not in FLOW_RATES:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        raw = dict(data["settings"])
        raw["distances"] = tuple(raw["distances"])
        return Settings(**raw), data["mode"], data["scenario"], data["flow"]
    raise ValueError("Tham số hoặc định dạng không hợp lệ")
