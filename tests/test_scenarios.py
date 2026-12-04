import unittest
import tempfile
from pathlib import Path
from config.settings import Settings
from core.simulation_engine import SimulationEngine
from scenarios.scenario_manager import save_scenario, load_scenario
from analytics.traffic_analyzer import summarize

class ScenarioTests(unittest.TestCase):
    def test_same_input_schedule(self):
        a=SimulationEngine(mode="MULTI",scenario="BASELINE",flow="HIGH").run()
        b=SimulationEngine(mode="MULTI",scenario="GREEN_WAVE",flow="HIGH").run()
        self.assertEqual(a.requested,b.requested)
        self.assertEqual(a.settings,b.settings)
        va={v.id:v.scheduled for v in a.active+a.completed}
        vb={v.id:v.scheduled for v in b.active+b.completed}
        for i in va.keys() & vb.keys(): self.assertEqual(va[i],vb[i])
    def test_reproducible(self):
        self.assertEqual(summarize(SimulationEngine(mode="MULTI").run()),summarize(SimulationEngine(mode="MULTI").run()))
    def test_playback_fps_independent(self):
        a=SimulationEngine(Settings(duration=20)); b=SimulationEngine(Settings(duration=20))
        a.paused=b.paused=False
        for _ in range(1200): a.advance(1/60,1)
        for _ in range(60): b.advance(1/30,10)
        self.assertEqual(a.time,b.time)
        self.assertEqual(a.active,b.active)
    def test_pause_resume(self):
        e=SimulationEngine(); e.advance(2,5)
        self.assertEqual(e.time,0)
        e.paused=False; e.advance(2,5)
        self.assertEqual(e.time,10)
        e.paused=True; e.advance(2,5)
        self.assertEqual(e.time,10)
    def test_save_load_custom(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            e=SimulationEngine(Settings(design_speed=12,duration=200),"MULTI","BASELINE","HIGH")
            p=Path(d)/"scenario.json"; save_scenario(p,e)
            saved=json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(saved["che_do"],"NHIEU_XE")
            self.assertEqual(saved["phuong_an"],"DONG_PHA_BASELINE")
            self.assertEqual(saved["muc_luu_luong"],"CAO")
            self.assertEqual(saved["q_in_xe_h"],1800)
            self.assertEqual(saved["Offset_ABCD_s"],[0.0,0.0,0.0,0.0])
            self.assertEqual(saved["cau_hinh"]["V_thiet_ke_ms"],12)
            f=SimulationEngine(*load_scenario(p))
            self.assertEqual((f.settings,f.mode,f.scenario,f.flow),(e.settings,e.mode,e.scenario,e.flow))
            self.assertEqual(summarize(e.run()),summarize(f.run()))
            # Kiểm tra tương thích ngược khi tải file JSON tiếng Việt cũ và tiếng Anh cũ.
            legacy_vi=Path(d)/"legacy_vi.json"
            legacy_vi.write_text(json.dumps({
                "phien_ban":1,"che_do":"NHIEU_XE","phuong_an":"DONG_PHA_BASELINE","luu_luong":"CAO",
                "cau_hinh":{"khoang_cach_m":[500.0,500.0,500.0],"van_toc_thiet_ke_ms":12,"den_xanh_s":40.0,
                            "den_vang_s":3.0,"den_do_s":77.0,"chu_ky_s":120.0,"buoc_thoi_gian_dt_s":0.05,
                            "chieu_dai_xe_m":4.5,"khoang_ho_an_toan_m":2.5,"thoi_luong_mo_phong_s":200,
                            "thoi_diem_xuat_phat_s":0.0}
            }),encoding="utf-8")
            fv=SimulationEngine(*load_scenario(legacy_vi))
            self.assertEqual((fv.settings,fv.mode,fv.scenario,fv.flow),(e.settings,e.mode,e.scenario,e.flow))
            legacy=Path(d)/"legacy.json"
            legacy.write_text(json.dumps({"version":1,"settings":e.settings.to_dict(),"mode":"MULTI","scenario":"BASELINE","flow":"HIGH"}),encoding="utf-8")
            g=SimulationEngine(*load_scenario(legacy))
            self.assertEqual((g.settings,g.mode,g.scenario,g.flow),(e.settings,e.mode,e.scenario,e.flow))
    def test_load_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.json"
            for text in ('{}','not json','{"version": 2}'):
                p.write_text(text)
                with self.assertRaises(ValueError): load_scenario(p)
    def test_invalid_choices(self):
        for kw in ({"mode":"bad"},{"scenario":"bad"},{"flow":"bad"}):
            with self.assertRaises(ValueError): SimulationEngine(**kw)

    def test_fractional_duration(self):
        e=SimulationEngine(Settings(duration=1.023)).run()
        self.assertEqual(e.time,1.023)
        self.assertAlmostEqual(e.active[0].x,10.23)
        for wall, playback in [(1.023,1),(.1023,10)]:
            live=SimulationEngine(Settings(duration=1.023))
            live.paused=False
            live.advance(wall,playback)
            self.assertTrue(live.done)
            self.assertEqual(live.time,e.time)
            self.assertEqual(live.active,e.active)
        for value in (float("nan"),float("inf")):
            with self.assertRaises(ValueError): live.advance(value)
            with self.assertRaises(ValueError): live.advance(1,value)
