import unittest
from config.settings import Settings
from core.offset_calculator import calculate_offsets

class OffsetTests(unittest.TestCase):
    def test_default_offsets(self):
        self.assertEqual(calculate_offsets(Settings()), (0,50,100,30))
    def test_phases_sum(self):
        s=Settings()
        self.assertEqual(s.cycle,120)
        self.assertEqual(s.green+s.yellow+s.red,s.cycle)
    def test_configuration_validation(self):
        for kw in ({"design_speed":0},{"cycle":100},{"distances":(500,500)},
                   {"dt":1},{"departure":-1},{"duration":float("nan")},{"safe_gap":-1}):
            with self.subTest(kw=kw), self.assertRaises(ValueError): Settings(**kw)
    def test_custom_configuration(self):
        self.assertEqual(calculate_offsets(Settings(design_speed=20)), (0,25,50,75))
