import unittest
from config.settings import Settings, FLOW_RATES
from core.simulation_engine import SimulationEngine

class VehicleTests(unittest.TestCase):
    def test_single_wave_pass_times(self):
        e=SimulationEngine(Settings(duration=300)).run(); v=e.completed[0]
        self.assertEqual([v.events[i]["passed"] for i in range(4)], [0,50,100,150])
        self.assertEqual((v.waiting,v.stops,v.finished),(0,0,150))
        self.assertEqual(len(e.completed),1)
    def test_baseline_stops_resume(self):
        e=SimulationEngine(Settings(duration=400),scenario="BASELINE").run(); v=e.completed[0]
        self.assertEqual([v.events[i]["passed"] for i in range(4)], [0,120,240,360])
        self.assertAlmostEqual(v.waiting,210)
        self.assertEqual(v.stops,3)
        self.assertEqual(v.events[1]["expected"],50)
        self.assertEqual(v.events[1]["arrival"],50)
        self.assertEqual(v.events[1]["arrival_state"],"RED")
    def test_yellow_arrival_must_wait(self):
        e=SimulationEngine(Settings(departure=40,duration=300)).run()
        v=(e.completed+e.active)[0]
        self.assertEqual(v.events[0]["arrival_state"],"YELLOW")
        self.assertEqual(v.events[0]["passed"],120)
    def test_red_standing_not_duplicate_stops(self):
        e=SimulationEngine(Settings(duration=100),scenario="BASELINE").run()
        self.assertEqual(e.active[0].x,500)
        self.assertEqual(e.active[0].speed,0)
        self.assertEqual(e.active[0].stops,1)
    def test_all_flow_levels_both_scenarios(self):
        for flow in FLOW_RATES:
            for scenario in ("BASELINE","GREEN_WAVE"):
                with self.subTest(flow=flow,scenario=scenario):
                    e=SimulationEngine(Settings(duration=900),"MULTI",scenario,flow)
                    last_positions={}
                    while not e.done:
                        e.step()
                        for a,b in zip(e.active,e.active[1:]):
                            self.assertGreaterEqual(a.x-b.x,7-1e-7)
                            self.assertLess(a.id,b.id)
                        for v in e.active:
                            self.assertLessEqual(v.x,e.settings.positions[v.next_signal]+1e-7)
                            self.assertGreaterEqual(v.x,last_positions.get(v.id,0))
                            self.assertGreaterEqual(v.speed,0)
                            self.assertLessEqual(v.speed,10+1e-6)
                            self.assertGreaterEqual(v.waiting,0)
                            last_positions[v.id]=v.x
                    self.assertGreater(len(e.completed),0)
                    ids=[v.id for v in e.completed]
                    self.assertEqual(ids,sorted(set(ids)))
                    for v in e.completed+e.active:
                        for i,ev in v.events.items():
                            if ev["passed"] is not None:
                                self.assertEqual(e.signals[i].state(ev["passed"]),"GREEN")
    def test_blocked_source_backlog(self):
        e=SimulationEngine(Settings(duration=100),"MULTI","BASELINE","HIGH").run()
        self.assertGreater(e.requested-e.generated,0)
    def test_finished_removed(self):
        e=SimulationEngine(Settings(duration=200)).run()
        self.assertEqual(len(e.active),0)
        self.assertEqual(len(e.completed),1)
