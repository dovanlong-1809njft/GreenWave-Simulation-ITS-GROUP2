from dataclasses import dataclass, field

@dataclass
class Vehicle:
    id: int
    scheduled: float
    entered: float
    x: float = 0.  # Tọa độ đầu xe, không phải tâm xe.
    speed: float = 0.
    waiting: float = 0.
    stops: int = 0
    stopped: bool = False
    next_signal: int = 0
    finished: float | None = None
    events: dict = field(default_factory=dict)
