"""Điểm vào ứng dụng. Logic vật lý nằm trong core/, không nằm trong vòng lặp vẽ."""
import argparse
from pathlib import Path
from config.settings import Settings
from scenarios.scenario_manager import load_scenario
from core.simulation_engine import SimulationEngine

# [VD-14] KHỞI ĐỘNG. Input: CLI; Output: ứng dụng Pygame hoặc thí nghiệm CSV.
def main():
    p = argparse.ArgumentParser(description="Mô phỏng Green Wave Pygame")
    p.add_argument("--compare", action="store_true", help="Chạy tám lượt đối chứng, xuất CSV")
    p.add_argument("--load", type=Path, help="Tải cấu hình JSON đã lưu")
    p.add_argument("--duration", type=float, default=600.)
    p.add_argument("--frames", type=int, help="Số khung hình tối đa để kiểm tra GUI")
    p.add_argument("--screenshot", help="Lưu ảnh khi thoát")
    args = p.parse_args()
    if args.compare:
        from analytics.report_generator import compare
        for row in compare(Settings(duration=args.duration)):
            print(row)
        return
    engine = SimulationEngine(*load_scenario(args.load)) if args.load else SimulationEngine(Settings(duration=args.duration))
    from ui.app import Application
    Application(engine).run(args.frames, args.screenshot)

if __name__ == "__main__":
    main()
