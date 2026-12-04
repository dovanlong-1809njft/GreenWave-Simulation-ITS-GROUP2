import unittest
from config.settings import Settings
from models.traffic_signal import TrafficSignal
from core.simulation_engine import SimulationEngine

class SignalTests(unittest.TestCase):
    def test_boundaries(self):
        s=TrafficSignal(0,Settings())
        for t,want in [(0,"GREEN"),(39.999,"GREEN"),(40,"YELLOW"),(42.999,"YELLOW"),
                       (43,"RED"),(50,"RED"),(100,"RED"),(119.999,"RED"),(120,"GREEN"),(150,"GREEN")]:
            with self.subTest(t=t): self.assertEqual(s.state(t),want)
    def test_d_modulo(self):
        s=TrafficSignal(30,Settings())
        self.assertEqual(s.state(0),"RED")
        self.assertEqual(s.state(30),"GREEN")
        self.assertEqual(s.state(150),"GREEN")
    def test_all_nodes_times(self):
        e=SimulationEngine()
        expected=["GRGR","YRRG","RRRG","RGRG","RRGR","GRGR","GRRG"]
        for t,want in zip([0,40,43,50,100,120,150],expected):
            self.assertEqual(''.join(s.state(t)[0] for s in e.signals),want)
    def test_countdown(self):
        s=TrafficSignal(0,Settings())
        for t,n in [(0,40),(39.99,1),(40,3),(43,77),(120,40)]:
            self.assertEqual(s.remaining(t),n)
