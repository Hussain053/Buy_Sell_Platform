import unittest

from app.services.execution_engine import estimate_cost, max_affordable_quantity


class ExecutionSizingTests(unittest.TestCase):
    def test_estimates_premium_with_live_multiplier_and_fee_cap(self):
        product = {
            "contract_value": "0.001",
            "taker_commission_rate": "0.0001",
            "product_specs": {"premium_commission_rate": "0.035"},
        }
        cost = estimate_cost("300", product, "50000", 1)
        self.assertAlmostEqual(float(cost["premium_usd"]), 0.3)
        self.assertAlmostEqual(float(cost["fee_usd"]), 0.0059)
        self.assertAlmostEqual(float(cost["total_usd"]), 0.3059)

    def test_quantity_stays_under_usd_budget_and_contract_cap(self):
        self.assertEqual(max_affordable_quantity(3, 0.75, 10), 4)
        self.assertEqual(max_affordable_quantity(3, 0.75, 2), 2)
        self.assertEqual(max_affordable_quantity(0.5, 0.75, 10), 0)


if __name__ == "__main__":
    unittest.main()
