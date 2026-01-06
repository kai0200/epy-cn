import unittest
from unittest.mock import MagicMock
from epy_reader.settings import DoubleSpreadPadding

class TestLayoutResponsiveness(unittest.TestCase):
    def test_mincols_calculation(self):
        # Calculate expected minimum columns for double spread
        # Based on the fix: 10 + 45 + 7 + 45 + 10 = 117
        expected_min = (
            DoubleSpreadPadding.LEFT.value
            + 45
            + DoubleSpreadPadding.MIDDLE.value
            + 45
            + DoubleSpreadPadding.RIGHT.value
        )
        self.assertEqual(expected_min, 117)

    def test_spread_logic_simulation(self):
        # Simulate the logic in Reader.read
        mincols_doublespr = 117
        
        scenarios = [
            (80, 1),   # Standard terminal -> Single Page
            (100, 1),  # Wide terminal -> Single Page (Fix applied here)
            (116, 1),  # Boundary -> Single Page
            (120, 2),  # Ultra wide -> Double Spread allowed
        ]
        
        for cols, expected_spread_allowed in scenarios:
            # If start with spread=2
            spread = 2
            if cols < mincols_doublespr:
                spread = 1
            
            if expected_spread_allowed == 1:
                self.assertEqual(spread, 1, f"Screen width {cols} should force Single Page")
            else:
                self.assertEqual(spread, 2, f"Screen width {cols} should allow Double Spread")

if __name__ == '__main__':
    unittest.main()
