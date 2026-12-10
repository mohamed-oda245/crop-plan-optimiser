"""Checks that the plan respects every limit and that the risk weight does work."""

import unittest

from src.optimise import (
    BUDGET_EGP,
    LAND_FEDDAN,
    MAX_FEDDAN_PER_CROP,
    MIN_LEGUME_FEDDAN,
    MIN_WHEAT_FEDDAN,
    WATER_M3,
    load_crops,
    solve,
)

CROPS = load_crops()
BY_NAME = {crop.name: crop for crop in CROPS}


class PlanRespectsLimits(unittest.TestCase):
    def setUp(self):
        self.plan = solve(CROPS, risk_weight=0.5)

    def test_solver_finds_a_plan(self):
        self.assertEqual(self.plan.status, "Optimal")

    def test_land_limit(self):
        self.assertLessEqual(self.plan.land_used, LAND_FEDDAN + 1e-6)

    def test_budget_limit(self):
        self.assertLessEqual(self.plan.budget_used, BUDGET_EGP + 1.0)

    def test_water_limit(self):
        self.assertLessEqual(self.plan.water_used, WATER_M3 + 1.0)

    def test_no_crop_over_rotation_cap(self):
        for name, feddan in self.plan.allocation.items():
            self.assertLessEqual(feddan, MAX_FEDDAN_PER_CROP + 1e-6, name)

    def test_no_negative_area(self):
        for name, feddan in self.plan.allocation.items():
            self.assertGreaterEqual(feddan, 0.0, name)

    def test_wheat_minimum_kept(self):
        self.assertGreaterEqual(self.plan.allocation["wheat"], MIN_WHEAT_FEDDAN - 1e-6)

    def test_legume_minimum_kept(self):
        legume = sum(a for n, a in self.plan.allocation.items() if BY_NAME[n].group == "legume")
        self.assertGreaterEqual(legume, MIN_LEGUME_FEDDAN - 1e-6)

    def test_totals_match_the_allocation(self):
        profit = sum(BY_NAME[n].profit * a for n, a in self.plan.allocation.items())
        risk = sum(BY_NAME[n].risk * a for n, a in self.plan.allocation.items())
        water = sum(BY_NAME[n].water * a for n, a in self.plan.allocation.items())
        budget = sum(BY_NAME[n].cost * a for n, a in self.plan.allocation.items())
        self.assertAlmostEqual(profit, self.plan.profit, places=1)
        self.assertAlmostEqual(risk, self.plan.risk, places=1)
        self.assertAlmostEqual(water, self.plan.water_used, places=1)
        self.assertAlmostEqual(budget, self.plan.budget_used, places=1)

    def test_objective_is_profit_minus_risk_penalty(self):
        expected = self.plan.profit - 0.5 * self.plan.risk
        self.assertAlmostEqual(expected, self.plan.objective, places=1)


class RiskWeightChangesThePlan(unittest.TestCase):
    def test_higher_weight_buys_less_risk(self):
        careful = solve(CROPS, risk_weight=2.0)
        greedy = solve(CROPS, risk_weight=0.0)
        self.assertLess(careful.risk, greedy.risk)
        self.assertLess(careful.profit, greedy.profit)

    def test_zero_weight_is_the_most_profitable_plan(self):
        greedy = solve(CROPS, risk_weight=0.0)
        for weight in (0.5, 1.0, 1.5, 2.0):
            self.assertLessEqual(solve(CROPS, risk_weight=weight).profit, greedy.profit + 1.0)

    def test_negative_weight_is_rejected(self):
        with self.assertRaises(ValueError):
            solve(CROPS, risk_weight=-0.1)


if __name__ == "__main__":
    unittest.main()
