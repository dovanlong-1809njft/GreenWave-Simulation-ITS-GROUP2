from pathlib import Path
import pygame
from core.simulation_engine import SimulationEngine
from scenarios.scenario_manager import save_scenario, load_scenario
from config.settings import FLOW_RATES
from analytics.report_generator import export
from ui.renderer import Renderer

def default_export_dir():
    downloads = Path.home() / "Downloads"
    return downloads if downloads.is_dir() else Path("results")

class Application:
    def __init__(self, engine, export_dir=None):
        self.engine = engine
        self.compare_engine = None
        self.export_dir = Path(export_dir) if export_dir is not None else default_export_dir()
        self.renderer = Renderer()
        self.playback = 5
        self.message = ""
        self.running = True

    def _export_with_fallback(self, engine):
        base = f"{engine.mode}_{engine.scenario}_{engine.flow}"
        try:
            export(engine, self.export_dir, base)
            return base, False
        except PermissionError:
            # Nếu file cũ đang bị Excel/WPS khóa, tự động lưu sang tên mới (_2, _3...) để không gián đoạn demo.
            for idx in range(2, 100):
                alt = f"{base}_{idx}"
                if any((self.export_dir / f"{alt}_{k}.csv").exists() for k in ("summary", "vehicles", "events")):
                    continue
                export(engine, self.export_dir, alt)
                return alt, True
            raise

    # [VD-13] ĐIỀU KHIỂN CHUNG. Chuột và bàn phím cùng gọi một hành động.
    def handle_action(self, action):
        e = self.engine
        if action == "quit":
            self.running = False
        elif action == "start":
            if e.done:
                self.message = "Đã hết thời lượng. Nhấp Đặt lại trước khi chạy lượt mới."
            else:
                e.paused = False
                if self.compare_engine is not None:
                    self.compare_engine.paused = False
                self.message = "Đang chạy so sánh song song." if self.compare_engine is not None else "Đang chạy mô phỏng."
        elif action == "pause":
            e.paused = True
            if self.compare_engine is not None:
                self.compare_engine.paused = True
            self.message = "Đã tạm dừng. Nhấp Chạy / Tiếp tục để tiếp tục."
        elif action in ("slower", "faster"):
            self.playback = max(1,min(20,self.playback + (1 if action=="faster" else -1)))
        elif action in ("export", "save", "load"):
            try:
                if action == "export":
                    p1, renamed1 = self._export_with_fallback(e)
                    if self.compare_engine is not None:
                        p2, renamed2 = self._export_with_fallback(self.compare_engine)
                        note = f" ({p1} & {p2})" if (renamed1 or renamed2) else ""
                        self.message = f"Đã xuất CSV (Baseline & Green Wave){note} vào {self.export_dir}."
                    else:
                        note = f" (file cũ đang mở, đã lưu thành {p1}_*.csv)" if renamed1 else ""
                        self.message = f"Đã xuất CSV{note} vào {self.export_dir}."
                elif action == "save":
                    save_scenario("results/scenario.json",e)
                    self.message = "Đã lưu results/scenario.json (chỉ cấu hình, không lưu phiên)."
                else:
                    self.engine = SimulationEngine(*load_scenario("results/scenario.json"))
                    self.compare_engine = None
                    self.message = "Đã tải JSON, đặt lại và tạm dừng."
            except (OSError, ValueError, TypeError, KeyError) as err:
                self.message = f"Không thực hiện được {action}: {err}"
        elif action == "compare":
            self.engine = SimulationEngine(e.settings, e.mode, "BASELINE", e.flow)
            self.compare_engine = SimulationEngine(e.settings, e.mode, "GREEN_WAVE", e.flow)
            self.message = "Chế độ So sánh 2 tuyến (Baseline trên / Green Wave dưới). Nhấp Chạy / Tiếp tục."
        elif action in ("reset","single","multi","baseline","green","low","medium","high"):
            mode,scenario,flow = e.mode,e.scenario,e.flow
            if action in ("single","multi"): mode=action.upper()
            if action in ("baseline","green"):
                scenario="BASELINE" if action=="baseline" else "GREEN_WAVE"
                self.compare_engine = None
            if action in ("low","medium","high"): flow=action.upper()
            if self.compare_engine is not None:
                self.engine = SimulationEngine(e.settings, mode, "BASELINE", flow)
                self.compare_engine = SimulationEngine(e.settings, mode, "GREEN_WAVE", flow)
                self.message = "Đã đặt lại 2 tuyến so sánh. Nhấp Chạy / Tiếp tục để bắt đầu."
            else:
                self.engine=SimulationEngine(e.settings,mode,scenario,flow)
                self.message="Đã đặt lại. Nhấp Chạy / Tiếp tục để bắt đầu."

    def handle_key(self, key):
        actions = {pygame.K_ESCAPE:"quit",pygame.K_RETURN:"start",pygame.K_r:"reset",
                   pygame.K_1:"single",pygame.K_2:"multi",pygame.K_b:"baseline",pygame.K_g:"green",
                   pygame.K_c:"compare",
                   pygame.K_UP:"faster",pygame.K_DOWN:"slower",pygame.K_e:"export",pygame.K_s:"save",pygame.K_l:"load"}
        if key==pygame.K_SPACE:
            self.handle_action("start" if self.engine.paused else "pause")
        elif key==pygame.K_f:
            flows=list(FLOW_RATES)
            self.handle_action(flows[(flows.index(self.engine.flow)+1)%3].lower())
        elif key in actions:
            self.handle_action(actions[key])

    def handle_mouse(self, pos, button=1):
        """Hit-test đúng vùng nút vẽ; chuột phải và khoảng trống không có tác dụng."""
        if button != 1:
            return None
        for action,rect in self.renderer.buttons.items():
            if rect.collidepoint(pos):
                self.handle_action(action)
                return action
        return None

    def run(self, frames=None, screenshot=None):
        clock = pygame.time.Clock()
        count = 0
        try:
            while self.running:
                elapsed = min(clock.tick(60) / 1000, 0.1)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        self.handle_key(event.key)
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        pos=self.renderer.to_canvas(event.pos)
                        self.handle_mouse(pos,event.button)
                self.engine.advance(elapsed, self.playback)
                if self.compare_engine is not None:
                    self.compare_engine.advance(elapsed, self.playback)
                self.renderer.draw(self.engine, self.playback, self.message, self.compare_engine)
                count += 1
                if frames is not None and count >= frames:
                    break
            if screenshot:
                Path(screenshot).parent.mkdir(parents=True, exist_ok=True)
                pygame.image.save(self.renderer.window, screenshot)
        finally:
            pygame.quit()
