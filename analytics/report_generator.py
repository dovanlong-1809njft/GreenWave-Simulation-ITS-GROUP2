import csv
from pathlib import Path
from analytics.traffic_analyzer import summarize
from core.simulation_engine import SimulationEngine
from scenarios.scenario_manager import MODE_TO_VI, SCENARIO_TO_VI, FLOW_TO_VI

STATE_TO_VI = {"GREEN": "XANH", "YELLOW": "VANG", "RED": "DO"}

# Ánh xạ cột summary theo 4 nhóm: Cấu hình (Bài 04) → Băng thông lý thuyết (Bài 04.28)
# → Thông số dòng xe thực đo (Bài 02) → Hiệu quả giảm trễ & hàng chờ (Bài 04.13).
SUMMARY_TO_ITS = {
    "mode": "che_do",
    "scenario": "phuong_an",
    "flow": "muc_luu_luong",
    "segment_distances_m": "L_nut_m",
    "corridor_length_m": "L_tong_m",
    "design_speed_ms": "V_thiet_ke_ms",
    "cycle_s": "C_chu_ky_s",
    "green_s": "G_xanh_s",
    "offsets_s": "Offset_ABCD_s",
    "input_flow_veh_h": "q_in_xe_h",
    "headway_s": "h_headway_s",
    "bandwidth_s": "BW_bang_thong_s",
    "bandwidth_efficiency_pct": "BE_hieu_suat_pct",
    "bandwidth_capacity_veh_h": "BC_nang_luc_xe_h",
    "time": "T_mo_phong_s",
    "requested": "N_yeu_cau",
    "generated": "N_vao_lan",
    "source_backlog": "N_cho_vao_lan",
    "completed": "N_hoan_thanh",
    "active": "N_tren_tuyen",
    "moving": "N_dang_chay",
    "waiting": "N_dang_cho",
    "throughput_veh_h": "q_thong_luong_xe_h",
    "sms_ms": "u_s_SMS_ms",
    "sms_kmh": "u_s_SMS_kmh",
    "density_veh_km": "k_mat_do_xe_km",
    "nonstop_rate_pct": "ty_le_khong_dung_pct",
    "mean_travel_s": "T_ave_hanh_trinh_s",
    "mean_wait_s": "d_cho_tuyen_s",
    "mean_source_delay_s": "d_cho_vao_lan_s",
    "mean_total_s": "T_tong_s",
    "mean_stops": "Stops_tb_lan_dung",
    "queue_A": "Queue_A",
    "queue_B": "Queue_B",
    "queue_C": "Queue_C",
    "queue_D": "Queue_D",
}

def _fmt(val):
    return round(val, 4) if isinstance(val, float) else val

def _summary_row_its(summary):
    row = {}
    for k, col in SUMMARY_TO_ITS.items():
        v = summary.get(k)
        if k == "mode":
            v = MODE_TO_VI.get(v, v)
        elif k == "scenario":
            v = SCENARIO_TO_VI.get(v, v)
        elif k == "flow":
            v = FLOW_TO_VI.get(v, v)
        else:
            v = _fmt(v)
        row[col] = v
    return row

def write_csv(path, rows, fields):
    with Path(path).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

# [VD-10] XUẤT CSV. Input: engine; Output: summary, vehicles, events UTF-8 BOM theo ký hiệu ITS.
def export(engine, directory="results", prefix=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    prefix = prefix or f"{engine.mode}_{engine.scenario}_{engine.flow}"
    summary = _summary_row_its(summarize(engine))
    write_csv(directory / f"{prefix}_summary.csv", [summary], list(summary))
    total_length = engine.settings.positions[-1]
    vehicles, events = [], []
    for v in sorted(engine.completed + engine.active, key=lambda v: v.id):
        travel = (v.finished - v.entered) if v.finished is not None else None
        speed_ms = (total_length / travel) if (travel is not None and travel > 0) else None
        speed_kmh = (speed_ms * 3.6) if speed_ms is not None else None
        nonstop = ("CO" if v.stops == 0 else "KHONG") if v.finished is not None else "CHUA_HOAN_THANH"
        vehicles.append({
            "ma_xe": v.id,
            "t_len_lich_s": _fmt(v.scheduled),
            "t_vao_lan_s": _fmt(v.entered),
            "d_cho_vao_lan_s": _fmt(v.entered - v.scheduled),
            "t_hoan_thanh_s": _fmt(v.finished),
            "t_hanh_trinh_s": _fmt(travel),
            "u_i_toc_do_xe_ms": _fmt(speed_ms),
            "u_i_toc_do_xe_kmh": _fmt(speed_kmh),
            "d_cho_tuyen_s": _fmt(v.waiting),
            "Stops_so_lan_dung": v.stops,
            "so_nut_qua_xanh": v.next_signal,
            "khong_dung_A_D": nonstop,
        })
        for i, event in v.events.items():
            delay_node = (event["passed"] - event["arrival"]) if event["passed"] is not None else None
            events.append({
                "ma_xe": v.id,
                "giao_lo": "ABCD"[i],
                "offset_nut_s": _fmt(engine.signals[i].offset),
                "t_den_du_kien_s": _fmt(event["expected"]),
                "t_den_thuc_te_s": _fmt(event["arrival"]),
                "den_luc_den": STATE_TO_VI.get(event["arrival_state"], event["arrival_state"]),
                "t_qua_vach_s": _fmt(event["passed"]),
                "d_tai_nut_s": _fmt(delay_node),
                "den_luc_qua": STATE_TO_VI.get(event["pass_state"], event["pass_state"]),
            })
    write_csv(directory / f"{prefix}_vehicles.csv", vehicles,
              ["ma_xe", "t_len_lich_s", "t_vao_lan_s", "d_cho_vao_lan_s",
               "t_hoan_thanh_s", "t_hanh_trinh_s", "u_i_toc_do_xe_ms", "u_i_toc_do_xe_kmh",
               "d_cho_tuyen_s", "Stops_so_lan_dung", "so_nut_qua_xanh", "khong_dung_A_D"])
    write_csv(directory / f"{prefix}_events.csv", events,
              ["ma_xe", "giao_lo", "offset_nut_s", "t_den_du_kien_s", "t_den_thuc_te_s",
               "den_luc_den", "t_qua_vach_s", "d_tai_nut_s", "den_luc_qua"])
    return summary

# [VD-11] ĐỐI CHỨNG. Input: cùng cấu hình, lịch phát; Output: tám lượt đo.
def compare(settings, directory="results"):
    rows = []
    for mode, flow in [("SINGLE", "LOW"), ("MULTI", "LOW"), ("MULTI", "MEDIUM"), ("MULTI", "HIGH")]:
        for scenario in ("BASELINE", "GREEN_WAVE"):
            engine = SimulationEngine(settings, mode, scenario, flow).run()
            rows.append(export(engine, directory))
    write_csv(Path(directory)/"comparison.csv", rows, list(rows[0]))
    return rows
