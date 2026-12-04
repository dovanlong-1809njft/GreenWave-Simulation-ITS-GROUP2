import csv
import unittest
import tempfile
from pathlib import Path
from config.settings import Settings
from core.simulation_engine import SimulationEngine
from analytics.traffic_analyzer import summarize
from analytics.report_generator import export,compare

class AnalyticsTests(unittest.TestCase):
    def test_empty_no_division_by_zero(self):
        a=summarize(SimulationEngine())
        self.assertIsNone(a["mean_travel_s"])
        self.assertEqual(a["throughput_veh_h"],0)
    def test_means_completed_only(self):
        e=SimulationEngine(Settings(duration=300),"MULTI","GREEN_WAVE","LOW").run()
        a=summarize(e)
        self.assertGreater(a["active"],0)
        self.assertAlmostEqual(a["mean_travel_s"],sum(v.finished-v.entered for v in e.completed)/len(e.completed))
        self.assertEqual(a["generated"],a["completed"]+a["active"])
    def test_its_metrics_green_wave_vs_baseline(self):
        gw = SimulationEngine(Settings(duration=200), "SINGLE", "GREEN_WAVE", "LOW").run()
        ba = SimulationEngine(Settings(duration=400), "SINGLE", "BASELINE", "LOW").run()
        ag, ab = summarize(gw), summarize(ba)
        self.assertEqual(ag["offsets_s"], "0/50/100/30")
        self.assertEqual(ab["offsets_s"], "0/0/0/0")
        self.assertAlmostEqual(ag["bandwidth_s"], 40.0)
        self.assertAlmostEqual(ag["bandwidth_efficiency_pct"], 40.0 / 120.0 * 100.0)
        self.assertAlmostEqual(ab["bandwidth_s"], 0.0)
        self.assertAlmostEqual(ab["bandwidth_efficiency_pct"], 0.0)
        self.assertAlmostEqual(ag["sms_ms"], 10.0)
        self.assertAlmostEqual(ag["sms_kmh"], 36.0)
        self.assertAlmostEqual(ab["sms_ms"], 1500.0 / 360.0)
        self.assertAlmostEqual(ab["sms_kmh"], 15.0)
        self.assertEqual(ag["nonstop_rate_pct"], 100.0)
        self.assertEqual(ab["nonstop_rate_pct"], 0.0)
        # MULTI mode headway h, bandwidth capacity BC, density k
        mg = SimulationEngine(Settings(duration=300), "MULTI", "GREEN_WAVE", "HIGH").run()
        am = summarize(mg)
        self.assertEqual(am["input_flow_veh_h"], 1800)
        self.assertAlmostEqual(am["headway_s"], 2.0)
        self.assertAlmostEqual(am["bandwidth_capacity_veh_h"], 600.0)
        self.assertAlmostEqual(am["density_veh_km"], am["active"] / 1.5)
    def test_csv_actual_events(self):
        with tempfile.TemporaryDirectory() as d:
            e=SimulationEngine(Settings(duration=400),scenario="BASELINE").run()
            export(e,d,"run")
            with (Path(d)/"run_events.csv").open(encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),4)
            self.assertEqual(float(rows[3]["t_qua_vach_s"]),e.completed[0].events[3]["passed"])
            self.assertEqual(float(rows[3]["offset_nut_s"]),0.0)
            self.assertEqual(float(rows[1]["d_tai_nut_s"]),70.0)
            with (Path(d)/"run_vehicles.csv").open(encoding="utf-8-sig") as f: vrows=list(csv.DictReader(f))
            self.assertEqual(vrows[0]["khong_dung_A_D"],"KHONG")
            self.assertAlmostEqual(float(vrows[0]["u_i_toc_do_xe_kmh"]),15.0,places=3)
            with (Path(d)/"run_summary.csv").open(encoding="utf-8-sig") as f: srow=next(csv.DictReader(f))
            self.assertEqual(srow["Offset_ABCD_s"],"0/0/0/0")
            self.assertAlmostEqual(float(srow["u_s_SMS_kmh"]),15.0,places=3)
            self.assertEqual(float(srow["BW_bang_thong_s"]),0.0)
    def test_comparison_eight_runs(self):
        with tempfile.TemporaryDirectory() as d:
            rows=compare(Settings(duration=200),d)
            self.assertEqual(len(rows),8)
            self.assertTrue((Path(d)/"comparison.csv").is_file())
