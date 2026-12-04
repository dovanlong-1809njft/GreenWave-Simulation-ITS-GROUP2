"""Động cơ một làn xác định; không import Pygame. Dừng/khởi hành tức thời."""
import math
from config.settings import Settings, FLOW_RATES
from models.vehicle import Vehicle
from models.traffic_signal import TrafficSignal
from scenarios.scenario_manager import offsets, MODES

EPS = 1e-8

class SimulationEngine:
    def __init__(self, settings=None, mode="SINGLE", scenario="GREEN_WAVE", flow="LOW"):
        self.settings = settings or Settings()
        if mode not in MODES or flow not in FLOW_RATES:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        self.mode, self.scenario, self.flow = mode, scenario, flow
        self.signals = [TrafficSignal(o, self.settings) for o in offsets(self.settings, scenario)]
        self.tick = 0
        self.active, self.completed = [], []
        self.generated = 0
        self.next_request = self.settings.departure
        self.requested = 0
        self.paused = True
        self.accumulator = 0.

    @property
    def time(self):
        return min(round(self.tick * self.settings.dt, 9), self.settings.duration)

    @property
    def done(self):
        return self.time >= self.settings.duration - EPS

    # [VD-05] LỊCH PHÁT XE. Input: thời gian; Output: xe vào làn đủ chỗ, FIFO.
    def spawn(self, t):
        s = self.settings
        while self.next_request <= t + EPS:
            self.requested += 1
            if self.mode == "SINGLE":
                self.next_request = float("inf")
            else:
                self.next_request = s.departure + self.requested * 3600 / FLOW_RATES[self.flow]
        if self.generated >= self.requested:
            return
        if self.active and min(v.x for v in self.active) < s.vehicle_length + s.safe_gap - EPS:
            return
        scheduled = s.departure + (self.generated * 3600 / FLOW_RATES[self.flow] if self.mode == "MULTI" else 0)
        self.generated += 1
        self.active.append(Vehicle(self.generated, scheduled, t))

    # [VD-06] SỰ KIỆN ĐẾN/QUA. Input: xe, nút, thời gian; Output: bản ghi.
    def record_arrival(self, v, i, time):
        if i not in v.events:
            v.events[i] = {"expected": v.scheduled + self.settings.positions[i] / self.settings.design_speed,
                           "arrival": time, "arrival_state": self.signals[i].state(time), "passed": None,
                           "pass_state": None}

    # [VD-07] CHUYỂN ĐỘNG, VẠCH DỪNG, HÀNG CHỜ. Input: t; Output: t+dt.
    def step(self):
        if self.done:
            return
        s, t = self.settings, self.time
        dt = min(s.dt, s.duration - t)
        self.spawn(t)
        leader = None
        for v in self.active:
            old = v.x
            target = old + s.design_speed * dt
            if leader is not None:
                target = min(target, leader.x - s.vehicle_length - s.safe_gap)
            target = max(old, target)
            for i in range(v.next_signal, 4):
                line = s.positions[i]
                if target < line - EPS:
                    break
                at = round(t + max(0., line - old) / s.design_speed, 9)

                self.record_arrival(v, i, at)
                if self.signals[i].state(at) != "GREEN":
                    target = line
                    break
                v.events[i]["passed"] = at
                v.events[i]["pass_state"] = "GREEN"
                v.next_signal = i + 1
                if i == 3:
                    target = line
                    break
            distance = max(0., target - old)
            elapsed = v.events[3]["passed"] - t if v.next_signal == 4 else dt
            delay = max(0., elapsed - distance / s.design_speed)
            if delay < EPS:
                delay = 0.
            v.waiting += delay
            blocked = delay > EPS
            if blocked and not v.stopped:
                v.stops += 1
            v.stopped = blocked
            v.speed = distance / dt
            v.x = target
            if v.next_signal == 4:
                v.finished = v.events[3]["passed"]
                self.completed.append(v)
            leader = v
        self.active = [v for v in self.active if v.finished is None]
        self.tick += 1

    # [VD-08] TÁCH FPS VÀ VẬT LÝ. Input: giây thực, tốc độ phát; Output: bước cố định.
    def advance(self, wall_seconds, playback=1):
        if not math.isfinite(wall_seconds) or not math.isfinite(playback) or wall_seconds < 0 or playback <= 0:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        if self.paused:
            return
        self.accumulator += wall_seconds * playback
        while not self.done:
            step_duration = min(self.settings.dt, self.settings.duration - self.time)
            if self.accumulator + EPS < step_duration:
                break
            self.step()
            self.accumulator = max(0., self.accumulator - step_duration)

    def run(self):
        while not self.done:
            self.step()
        return self
