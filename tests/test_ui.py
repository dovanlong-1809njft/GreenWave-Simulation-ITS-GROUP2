import os
os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import unittest
import pygame
from core.simulation_engine import SimulationEngine
from ui.app import Application

class UITests(unittest.TestCase):
    def test_controls_reset_and_switch(self):
        app=Application(SimulationEngine())
        try:
            app.handle_key(pygame.K_RETURN); app.engine.advance(1)
            self.assertEqual(app.engine.time,1)
            app.handle_key(pygame.K_SPACE); app.engine.advance(1)
            self.assertEqual(app.engine.time,1)
            app.handle_key(pygame.K_SPACE); app.engine.advance(1)
            self.assertEqual(app.engine.time,2)
            for key in (pygame.K_2,pygame.K_b,pygame.K_f,pygame.K_r,pygame.K_1,pygame.K_g):
                app.handle_key(key)
                self.assertEqual(app.engine.time,0)
                self.assertTrue(app.engine.paused)
                self.assertFalse(app.engine.active)
            self.assertEqual(app.engine.mode,"SINGLE")
            self.assertEqual(app.engine.scenario,"GREEN_WAVE")
        finally: pygame.quit()
    def test_render_each_mode_and_flow(self):
        app=Application(SimulationEngine())
        try:
            for mode in ("SINGLE","MULTI"):
                for scenario in ("BASELINE","GREEN_WAVE"):
                    for flow in ("LOW","MEDIUM","HIGH"):
                        e=SimulationEngine(mode=mode,scenario=scenario,flow=flow)
                        for _ in range(100): e.step()
                        app.renderer.draw(e,5,"Kiểm tra render")
        finally: pygame.quit()

    def test_export_save_load_keys(self):
        import tempfile
        from pathlib import Path
        app=Application(SimulationEngine())
        try:
            expected_downloads=Path.home()/"Downloads"
            if expected_downloads.is_dir():
                self.assertEqual(app.export_dir,expected_downloads)
            with tempfile.TemporaryDirectory() as d:
                import os
                previous=os.getcwd()
                try:
                    os.chdir(d)
                    app.export_dir=Path(d)/"Downloads"
                    app.handle_key(pygame.K_RETURN)
                    app.engine.advance(1)
                    app.handle_key(pygame.K_e)
                    self.assertEqual(len(list(app.export_dir.glob("*.csv"))),3)
                    app.handle_key(pygame.K_s)
                    app.handle_key(pygame.K_2)
                    app.handle_key(pygame.K_l)
                    self.assertEqual(app.engine.mode,"SINGLE")
                    self.assertEqual(app.engine.time,0)
                    self.assertTrue(app.engine.paused)
                    original=app.engine
                    Path("results/scenario.json").write_text("{}")
                    app.handle_key(pygame.K_l)
                    self.assertIs(app.engine,original)
                    from unittest.mock import patch
                    for key,target in ((pygame.K_e,"ui.app.export"),(pygame.K_s,"ui.app.save_scenario")):
                        with patch(target,side_effect=PermissionError("locked file")):
                            app.handle_key(key)
                        self.assertIs(app.engine,original)
                        self.assertIn("Không",app.message)
                finally: os.chdir(previous)
        finally: pygame.quit()

    def test_mouse_controls_all_buttons(self):
        app=Application(SimulationEngine())
        def click(action):
            self.assertEqual(app.handle_mouse(app.renderer.buttons[action].center),action)
        try:
            click("start"); app.engine.advance(1)
            self.assertEqual(app.engine.time,1)
            click("pause");app.engine.advance(1)
            self.assertEqual(app.engine.time,1)
            click("pause");self.assertTrue(app.engine.paused)
            click("start");app.engine.advance(1)
            self.assertEqual(app.engine.time,2)
            for action,attr,expected in [("multi","mode","MULTI"),("single","mode","SINGLE"),
                ("baseline","scenario","BASELINE"),("green","scenario","GREEN_WAVE"),
                ("low","flow","LOW"),("medium","flow","MEDIUM"),("high","flow","HIGH")]:
                click(action)
                self.assertEqual(getattr(app.engine,attr),expected)
                self.assertEqual(app.engine.time,0)
                self.assertTrue(app.engine.paused)
                self.assertFalse(app.engine.active)
            app.engine.paused=False;app.engine.advance(1)
            click("reset");self.assertEqual(app.engine.time,0)
            for _ in range(30):click("faster")
            self.assertEqual(app.playback,20)
            for _ in range(30):click("slower")
            self.assertEqual(app.playback,1)
            click("quit");self.assertFalse(app.running)
        finally:pygame.quit()

    def test_mouse_export_save_load(self):
        import tempfile,json,csv
        from pathlib import Path
        app=Application(SimulationEngine())
        def click(action):app.handle_mouse(app.renderer.buttons[action].center)
        previous=os.getcwd()
        try:
            with tempfile.TemporaryDirectory() as d:
                try:
                    os.chdir(d)
                    app.export_dir=Path(d)/"Downloads"
                    click("start");app.engine.advance(1)
                    click("export")
                    files=list(app.export_dir.glob("*.csv"))
                    self.assertEqual(len(files),3)
                    with next(p for p in files if p.name.endswith("_summary.csv")).open(encoding="utf-8-sig") as f:
                        self.assertEqual(float(next(csv.DictReader(f))["T_mo_phong_s"]),1)
                    click("save")
                    self.assertEqual(json.loads(Path("results/scenario.json").read_text())["che_do"],"MOT_XE")
                    click("multi");click("baseline");click("high")
                    click("load")
                    self.assertEqual((app.engine.mode,app.engine.scenario,app.engine.flow),("SINGLE","GREEN_WAVE","LOW"))
                    self.assertTrue(app.engine.paused)
                    self.assertEqual(app.engine.time,0)
                    original=app.engine
                    Path("results/scenario.json").write_text("{}")
                    click("load");self.assertIs(app.engine,original)
                    self.assertIn("Không",app.message)
                finally: os.chdir(previous)
        finally:
            os.chdir(previous);pygame.quit()

    def test_mouse_hitboxes_and_labels(self):
        app=Application(SimulationEngine())
        try:
            items=list(app.renderer.buttons.items())
            for i,(name,rect) in enumerate(items):
                self.assertTrue(app.renderer.screen.get_rect().contains(rect))
                self.assertLessEqual(app.renderer.font.size(app.renderer.labels[name])[0],rect.width-8)
                for _,other in items[i+1:]:self.assertFalse(rect.colliderect(other))
            original=app.engine
            self.assertIsNone(app.handle_mouse((10,740)))
            self.assertIsNone(app.handle_mouse(app.renderer.buttons["multi"].center,3))
            self.assertIs(app.engine,original)
        finally:pygame.quit()

    def test_mouse_event_loop(self):
        app=Application(SimulationEngine())
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=app.renderer.to_window(app.renderer.buttons["start"].center)))
        app.run(frames=3)
        self.assertFalse(app.engine.paused)
        self.assertGreater(app.engine.time,0)

    def test_render_keeps_physics_unchanged(self):
        import copy
        app=Application(SimulationEngine(mode="MULTI",flow="HIGH"))
        try:
            for _ in range(2000):app.engine.step()
            state=copy.deepcopy(app.engine.__dict__)
            app.renderer.draw(app.engine,5)
            self.assertEqual(app.engine.__dict__,state)
        finally:pygame.quit()

    def test_scaled_window_individual_cars_fixed_view(self):
        import copy
        app=Application(SimulationEngine(mode="MULTI",flow="HIGH"))
        try:
            for _ in range(2000):app.engine.step()
            state=copy.deepcopy(app.engine.__dict__)
            app.renderer.draw(app.engine,5)
            known_ids={v.id for v in app.engine.active+app.engine.completed}
            self.assertTrue(set(app.renderer.drawn_vehicle_ids).issubset(known_ids))
            self.assertGreater(len(app.renderer.drawn_vehicle_ids),0)
            app.renderer.window=pygame.display.set_mode((800,600),pygame.RESIZABLE)
            app.renderer.draw(app.engine,5)
            for action,rect in app.renderer.buttons.items():
                mapped=app.renderer.to_canvas(app.renderer.to_window(rect.center))
                self.assertTrue(rect.collidepoint(mapped),action)
            area=app.renderer.display_area()
            self.assertTrue(app.renderer.window.get_rect().contains(area))
            self.assertFalse(hasattr(app.renderer,"zoom_view"))
            self.assertFalse(hasattr(app.renderer,"pan_view"))
            self.assertEqual([app.renderer.road_x(x,1500) for x in (0,500,1000,1500)],
                             [96,96+1000/3,96+2000/3,1096])
            app.renderer.draw(app.engine,5)
            self.assertEqual(app.engine.__dict__,state)
        finally:pygame.quit()

    def test_queue_sprites_match_physical_positions_and_spacing(self):
        import copy
        app=Application(SimulationEngine(mode="MULTI",scenario="BASELINE",flow="MEDIUM"))
        try:
            for _ in range(4191):app.engine.step()
            self.assertEqual(app.engine.time,209.55)
            before=copy.deepcopy(app.engine.__dict__)
            app.renderer.draw(app.engine,5)
            rects=app.renderer.vehicle_rects
            active_ids={v.id for v in app.engine.active}
            # 100% xe trong active đều phải được vẽ, không biến mất xe khi dồn hàng đèn đỏ.
            self.assertTrue(active_ids.issubset(set(rects)))
            for rect in rects.values():
                self.assertEqual(rect.w,14)
                self.assertEqual(rect.h,8)
                self.assertGreater(rect.top,434)
            rectangles=list(rects.values())
            for i,rect in enumerate(rectangles):
                for other in rectangles[i+1:]:self.assertFalse(rect.colliderect(other))
            ordered=sorted(app.engine.active,key=lambda v:v.x)
            for back,front in zip(ordered,ordered[1:]):self.assertGreaterEqual(front.x-back.x,7-1e-7)
            self.assertEqual(len(app.renderer.intersection_centers),4)
            self.assertEqual(app.engine.__dict__,before)
            self.assertFalse(hasattr(app.renderer,"auto_queue_view"))
        finally:pygame.quit()

    def test_png_assets_loaded_once_with_transparency(self):
        from unittest.mock import patch
        with patch("pygame.image.load",wraps=pygame.image.load) as loader:
            app=Application(SimulationEngine())
            try:
                self.assertEqual(loader.call_count,11)
                self.assertFalse(app.renderer.asset_errors)
                for image in app.renderer.assets.values():
                    self.assertTrue(image.get_flags() & pygame.SRCALPHA)
                    self.assertEqual(image.get_at((0,0)).a,0)
                    self.assertGreaterEqual(image.get_width(),320)
                for _ in range(3):app.renderer.draw(app.engine,5)
                self.assertEqual(loader.call_count,11)
                background=app.renderer.background_native
                from unittest.mock import patch
                with patch("pygame.transform.smoothscale",wraps=pygame.transform.smoothscale) as scaler:
                    for _ in range(3):app.renderer.draw(app.engine,5)
                    self.assertEqual(scaler.call_count,0)
                self.assertIs(app.renderer.background_native,background)
            finally:pygame.quit()

    def test_missing_png_assets_safe_fallback(self):
        import warnings
        from unittest.mock import patch
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            with patch("pygame.image.load",side_effect=pygame.error("missing asset")):
                app=Application(SimulationEngine())
                try:
                    self.assertEqual(len(app.renderer.asset_errors),11)
                    app.engine.step()
                    app.renderer.draw(app.engine,5)
                    self.assertTrue(any("LỖI ASSET" in item[1] for item in app.renderer.overlays if item[0]=="text"))
                    self.assertGreaterEqual(len(caught),11)
                finally:pygame.quit()

    def test_asset_mapping_is_only_visual(self):
        import copy
        app=Application(SimulationEngine(mode="MULTI",scenario="BASELINE",flow="HIGH"))
        try:
            for _ in range(2000):app.engine.step()
            state=copy.deepcopy(app.engine.__dict__)
            self.assertEqual([app.renderer.vehicle_style(i) for i in range(1,5)],["sedan","suv","sedan","suv"])
            app.renderer.draw(app.engine,5)
            self.assertEqual(app.engine.__dict__,state)
            images=[item for item in app.renderer.overlays if item[0]=="image"]
            self.assertEqual(len(images),len(app.engine.active)+len(app.renderer.exiting_vehicle_ids))
            self.assertEqual(len(images),len(app.renderer.drawn_vehicle_ids))
            self.assertTrue(all(any(item[1] is surface for surface in app.renderer.vehicle_sprites.values()) for item in images))
        finally:pygame.quit()

    def test_red_to_green_does_not_change_world_mapping(self):
        app=Application(SimulationEngine(mode="MULTI",scenario="BASELINE",flow="MEDIUM"))
        try:
            e=app.engine
            for _ in range(2399):e.step()
            app.renderer.draw(e,5)
            expected=list(app.renderer.intersection_centers)
            self.assertEqual(e.signals[1].state(e.time),"RED")
            for _ in range(3):e.step()
            app.renderer.draw(e,5)
            self.assertEqual(e.signals[1].state(e.time),"GREEN")
            self.assertEqual(app.renderer.intersection_centers,expected)
            pygame.event.post(pygame.event.Event(pygame.MOUSEWHEEL,y=4,x=0))
            e.paused=True
            app.run(frames=2)
            self.assertEqual(app.renderer.intersection_centers,expected)
        finally:pygame.quit()

    def test_legacy_zoom_state_cannot_move_fixed_view(self):
        app=Application(SimulationEngine(mode="MULTI",scenario="BASELINE",flow="MEDIUM"))
        try:
            for _ in range(4191):app.engine.step()
            app.renderer.draw(app.engine,5)
            original={key:tuple(rect) for key,rect in app.renderer.vehicle_rects.items()}
            points=list(app.renderer.intersection_centers)
            # Tiêm trạng thái cũ để kiểm tra hồi quy, không phải thuộc tính UI hiện tại.
            app.renderer.view_zoom=7.7
            app.renderer.view_left=.25
            app.renderer.draw(app.engine,5)
            self.assertEqual({key:tuple(rect) for key,rect in app.renderer.vehicle_rects.items()},original)
            self.assertEqual(app.renderer.intersection_centers,points)
            del app.renderer.view_zoom
            del app.renderer.view_left
        finally:pygame.quit()

    def test_tiny_window_resize_no_crash(self):
        app=Application(SimulationEngine(mode="MULTI",flow="HIGH"))
        try:
            for _ in range(100):app.engine.step()
            for size in ((1,1),(12,8),(800,600)):
                app.renderer.window=pygame.display.set_mode(size,pygame.RESIZABLE)
                area=app.renderer.display_area()
                self.assertGreaterEqual(area.w,1)
                self.assertGreaterEqual(area.h,1)
                cx,cy=app.renderer.to_canvas((0,0))
                self.assertTrue(isinstance(cx,float) and isinstance(cy,float))
                app.renderer.draw(app.engine,5)
        finally:pygame.quit()

    def test_smooth_interpolation_and_no_road_badges(self):
        import copy
        app=Application(SimulationEngine(mode="SINGLE",scenario="GREEN_WAVE",flow="LOW"))
        try:
            e=app.engine
            e.paused=False
            for _ in range(100):e.step()
            e.accumulator=0.
            before=copy.deepcopy(e.__dict__)
            app.renderer.draw(e,5)
            box0=next(item[2] for item in app.renderer.overlays if item[0]=="image")
            e.accumulator=e.settings.dt*0.6
            app.renderer.draw(e,5)
            box1=next(item[2] for item in app.renderer.overlays if item[0]=="image")
            self.assertGreater(box1[0],box0[0])
            e.accumulator=0.
            self.assertEqual(e.__dict__,before)
            # Không còn nhãn "xe đang chờ" / "xe di chuyển" vẽ trên mặt đường ở chế độ nhiều xe.
            e2=SimulationEngine(mode="MULTI",scenario="BASELINE",flow="HIGH")
            for _ in range(4200):e2.step()
            app.renderer.draw(e2,10)
            texts=[item[1] for item in app.renderer.overlays if item[0]=="text"]
            self.assertFalse(any("xe đang chờ" in t or "xe di chuyển" in t for t in texts))
        finally:pygame.quit()

    def test_exit_animation_after_intersection_d(self):
        import copy
        app=Application(SimulationEngine(mode="SINGLE",scenario="GREEN_WAVE",flow="LOW"))
        try:
            e=app.engine
            for _ in range(3040):e.step()  # t=152s, xe vừa qua vạch D lúc 150s
            self.assertEqual(len(e.active),0)
            self.assertEqual(len(e.completed),1)
            before=copy.deepcopy(e.__dict__)
            app.renderer.draw(e,5)
            self.assertEqual(app.renderer.exiting_vehicle_ids,[1])
            self.assertGreater(app.renderer.vehicle_rects[1].right,app.renderer.road_x(1500,1500))
            self.assertEqual(e.__dict__,before)
        finally:pygame.quit()

    def test_split_screen_compare_mode(self):
        import tempfile
        from pathlib import Path
        app=Application(SimulationEngine())
        previous=os.getcwd()
        try:
            self.assertEqual(app.handle_mouse(app.renderer.buttons["compare"].center),"compare")
            self.assertIsNotNone(app.compare_engine)
            self.assertEqual(app.engine.scenario,"BASELINE")
            self.assertEqual(app.compare_engine.scenario,"GREEN_WAVE")
            app.handle_mouse(app.renderer.buttons["multi"].center)
            app.handle_mouse(app.renderer.buttons["medium"].center)
            self.assertEqual((app.engine.mode,app.engine.flow),("MULTI","MEDIUM"))
            self.assertEqual((app.compare_engine.mode,app.compare_engine.flow),("MULTI","MEDIUM"))
            app.handle_mouse(app.renderer.buttons["start"].center)
            self.assertFalse(app.engine.paused)
            self.assertFalse(app.compare_engine.paused)
            for _ in range(4200):
                app.engine.step()
                app.compare_engine.step()
            self.assertEqual(app.engine.time,app.compare_engine.time)
            app.renderer.draw(app.engine,10,app.message,app.compare_engine)
            images=[item for item in app.renderer.overlays if item[0]=="image"]
            expected_cars=(len(app.engine.active)+len(app.renderer.exiting_vehicle_ids)+len(app.compare_engine.active))
            self.assertGreaterEqual(len(images),expected_cars)
            with tempfile.TemporaryDirectory() as d:
                try:
                    os.chdir(d)
                    app.export_dir=Path(d)/"Downloads"
                    app.handle_mouse(app.renderer.buttons["export"].center)
                    self.assertEqual(len(list(app.export_dir.glob("*.csv"))),6)
                finally:
                    os.chdir(previous)
            app.handle_mouse(app.renderer.buttons["green"].center)
            self.assertIsNone(app.compare_engine)
            self.assertEqual(app.engine.scenario,"GREEN_WAVE")
            app.handle_key(pygame.K_c)
            self.assertIsNotNone(app.compare_engine)
        finally:
            os.chdir(previous);pygame.quit()

    def test_export_fallback_when_file_locked(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from analytics.report_generator import export as real_export
        app=Application(SimulationEngine(mode="MULTI",scenario="BASELINE",flow="MEDIUM"))
        try:
            with tempfile.TemporaryDirectory() as d:
                app.export_dir=Path(d)
                def locked_once(engine, directory, prefix=None):
                    if prefix == "MULTI_BASELINE_MEDIUM":
                        raise PermissionError("locked by Excel/WPS")
                    return real_export(engine, directory, prefix)
                with patch("ui.app.export", side_effect=locked_once):
                    app.handle_action("export")
                self.assertIn("MULTI_BASELINE_MEDIUM_2", app.message)
                self.assertTrue((Path(d)/"MULTI_BASELINE_MEDIUM_2_summary.csv").is_file())
                self.assertTrue((Path(d)/"MULTI_BASELINE_MEDIUM_2_vehicles.csv").is_file())
                self.assertTrue((Path(d)/"MULTI_BASELINE_MEDIUM_2_events.csv").is_file())
        finally:
            pygame.quit()
