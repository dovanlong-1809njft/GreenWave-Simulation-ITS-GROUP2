from config.settings import FLOW_RATES

def _circular_bandwidth(settings, signals):
    """Băng thông xanh 1 chiều lý thuyết BW (s) ở tốc độ thiết kế V (Bài 04.28)."""
    cycle, green, speed = settings.cycle, settings.green, settings.design_speed
    intervals = [(0.0, cycle)]
    for pos, sig in zip(settings.positions, signals):
        delta = (pos / speed - sig.offset) % cycle
        if delta < 1e-9 or abs(delta - cycle) < 1e-9:
            delta = 0.0
        start = (-delta) % cycle
        if abs(start - cycle) < 1e-9:
            start = 0.0
        end = start + green
        allowed = [(start, end)] if end <= cycle + 1e-9 else [(start, cycle), (0.0, end - cycle)]
        nxt = []
        for a1, b1 in intervals:
            for a2, b2 in allowed:
                lo, hi = max(a1, a2), min(b1, b2)
                if hi - lo > 1e-9:
                    nxt.append((lo, hi))
        intervals = nxt
        if not intervals:
            return 0.0
    return round(sum(b - a for a, b in intervals), 6)

# [VD-09] CHỈ SỐ THỰC ĐO & ĐẠI LƯỢNG ITS. Input: engine; Output: tổng hợp xe hoàn thành và chỉ số Bài 02/04.
def summarize(engine):
    s = engine.settings
    done, active = engine.completed, engine.active
    n = len(done)
    mean = lambda values: sum(values) / n if n else None
    total_length = s.positions[-1]
    travel_times = [v.finished - v.entered for v in done]
    sum_travel = sum(travel_times)
    sms_ms = (n * total_length / sum_travel) if (n and sum_travel > 0) else None
    sms_kmh = sms_ms * 3.6 if sms_ms is not None else None
    density_veh_km = len(active) / (total_length / 1000.0)
    nonstop_rate_pct = (sum(v.stops == 0 for v in done) / n * 100.0) if n else None
    q_in = FLOW_RATES[engine.flow] if engine.mode == "MULTI" else None
    headway_s = (3600.0 / q_in) if q_in else None
    bw = _circular_bandwidth(s, engine.signals)
    be = bw / s.cycle * 100.0
    bc = (3600.0 * bw * 1 / (s.cycle * headway_s)) if headway_s else None
    return {
        "mode": engine.mode,
        "scenario": engine.scenario,
        "flow": engine.flow,
        "segment_distances_m": "/".join(f"{d:g}" for d in s.distances),
        "corridor_length_m": total_length,
        "design_speed_ms": s.design_speed,
        "cycle_s": s.cycle,
        "green_s": s.green,
        "offsets_s": "/".join(f"{sig.offset:g}" for sig in engine.signals),
        "input_flow_veh_h": q_in,
        "headway_s": headway_s,
        "bandwidth_s": bw,
        "bandwidth_efficiency_pct": be,
        "bandwidth_capacity_veh_h": bc,
        "time": engine.time,
        "requested": engine.requested,
        "generated": engine.generated,
        "source_backlog": engine.requested - engine.generated,
        "completed": n,
        "active": len(active),
        "waiting": sum(v.stopped for v in active),
        "moving": sum(not v.stopped for v in active),
        "throughput_veh_h": n * 3600 / engine.time if engine.time else 0,
        "sms_ms": sms_ms,
        "sms_kmh": sms_kmh,
        "density_veh_km": density_veh_km,
        "nonstop_rate_pct": nonstop_rate_pct,
        "mean_travel_s": mean(travel_times),
        "mean_wait_s": mean([v.waiting for v in done]),
        "mean_source_delay_s": mean([v.entered - v.scheduled for v in done]),
        "mean_total_s": mean([v.finished - v.scheduled for v in done]),
        "mean_stops": mean([v.stops for v in done]),
        **{f"queue_{name}": sum(v.stopped and v.next_signal == i for v in active)
           for i, name in enumerate("ABCD")},
    }
