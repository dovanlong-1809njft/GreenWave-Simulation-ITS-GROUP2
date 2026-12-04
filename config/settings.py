"""Thông số SI: mét, giây; cấu hình bất biến và kiểm tra đầu vào."""
from dataclasses import dataclass, asdict
import math

FLOW_RATES = {"LOW": 180, "MEDIUM": 600, "HIGH": 1800}  # Giá trị giả định xe/giờ.

@dataclass(frozen=True)
class Settings:
    distances: tuple = (500., 500., 500.)
    design_speed: float = 10.
    green: float = 40.
    yellow: float = 3.
    red: float = 77.
    cycle: float = 120.
    dt: float = .05
    vehicle_length: float = 4.5
    safe_gap: float = 2.5
    duration: float = 600.
    departure: float = 0.

    # [VD-01] KIỂM TRA CẤU HÌNH. Input: tham số; Output: hợp lệ hoặc ValueError.
    def __post_init__(self):
        values = [*self.distances, self.design_speed, self.green, self.yellow,
                  self.red, self.cycle, self.dt, self.vehicle_length, self.safe_gap, self.duration]
        if len(self.distances) != 3 or any(not math.isfinite(v) or v <= 0 for v in values):
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        if not math.isfinite(self.departure) or self.departure < 0:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        if not math.isclose(self.green + self.yellow + self.red, self.cycle):
            raise ValueError("Tham số hoặc định dạng không hợp lệ")
        if self.dt > .1 or self.design_speed * self.dt >= self.vehicle_length + self.safe_gap:
            raise ValueError("Tham số hoặc định dạng không hợp lệ")

    @property
    def positions(self):
        return (0., self.distances[0], sum(self.distances[:2]), sum(self.distances))

    def to_dict(self):
        return asdict(self)
