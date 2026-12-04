from dataclasses import dataclass
import math

@dataclass(frozen=True)
class TrafficSignal:
    offset: float
    settings: object

    # [VD-03] PHA TÍN HIỆU. Input: thời gian mô phỏng; Output: GREEN/YELLOW/RED.
    def state(self, time):
        p = round((time - self.offset) % self.settings.cycle, 9) % self.settings.cycle
        if p < self.settings.green:
            return "GREEN"
        if p < self.settings.green + self.settings.yellow:
            return "YELLOW"
        return "RED"

    def remaining(self, time):
        p = round((time - self.offset) % self.settings.cycle, 9) % self.settings.cycle
        end = (self.settings.green if p < self.settings.green else
               self.settings.green + self.settings.yellow if p < self.settings.green + self.settings.yellow
               else self.settings.cycle)
        return math.ceil(round(end - p, 9))
