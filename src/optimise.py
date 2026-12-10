"""Crop plan optimiser.

A small linear program, solved with PuLP, that answers one question: with 50
feddans of land, a fixed budget, a water allowance and rotation rules, how many
feddans of each of five crops should be planted to make the most money without
taking on more risk than the risk weight allows?

The figures in data/crop_data.csv are illustrative, set by hand for this
exercise. They are not records from a real farm. See data/assumptions.md.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

import pulp

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "crop_data.csv"

# Limits the plan has to respect. All areas in feddans, money in EGP, water in m3.
LAND_FEDDAN = 50
BUDGET_EGP = 2_400_000
WATER_M3 = 320_000
MAX_FEDDAN_PER_CROP = 15     # rotation: no crop takes more than 30% of the land
MIN_WHEAT_FEDDAN = 8         # staple requirement kept in the plan
MIN_LEGUME_FEDDAN = 5        # clover, to keep the rotation going


@dataclass(frozen=True)
class Crop:
    name: str
    group: str
    yield_t: float           # tonnes per feddan
    price: float             # EGP per tonne
    cost: float              # EGP per feddan
    water: float             # m3 per feddan
    risk: float              # EGP per feddan, spread of profit around its mean

    @property
    def revenue(self) -> float:
        return self.yield_t * self.price

    @property
    def profit(self) -> float:
        return self.revenue - self.cost


@dataclass
class Plan:
    risk_weight: float
    allocation: dict[str, float]
    status: str
    profit: float = 0.0
    risk: float = 0.0
    objective: float = 0.0
    land_used: float = 0.0
    budget_used: float = 0.0
    water_used: float = 0.0
    binding: list[str] = field(default_factory=list)


def load_crops(path: Path = DATA_PATH) -> list[Crop]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [
            Crop(
                name=row["crop"],
                group=row["group"],
                yield_t=float(row["yield_t_per_feddan"]),
                price=float(row["price_egp_per_t"]),
                cost=float(row["cost_egp_per_feddan"]),
                water=float(row["water_m3_per_feddan"]),
                risk=float(row["risk_egp_per_feddan"]),
            )
            for row in csv.DictReader(fh)
        ]


def solve(crops: list[Crop], risk_weight: float = 0.5) -> Plan:
    """Maximise expected profit minus risk_weight * risk.

    The risk term is a linear penalty: each crop carries a spread per feddan
    and the plan pays for the spread it takes on. It is a stand-in for a full
    variance model, not a probability of loss.
    """
    if risk_weight < 0:
        raise ValueError("risk_weight must be zero or positive")

    problem = pulp.LpProblem("crop_plan", pulp.LpMaximize)
    area = {
        crop.name: pulp.LpVariable(f"area_{crop.name}", lowBound=0)
        for crop in crops
    }

    # Money made minus the price of the risk taken on.
    problem += pulp.lpSum(
        (crop.profit - risk_weight * crop.risk) * area[crop.name] for crop in crops
    )

    problem += pulp.lpSum(area.values()) <= LAND_FEDDAN, "land"
    problem += (
        pulp.lpSum(crop.cost * area[crop.name] for crop in crops) <= BUDGET_EGP,
        "budget",
    )
    problem += (
        pulp.lpSum(crop.water * area[crop.name] for crop in crops) <= WATER_M3,
        "water",
    )
    for crop in crops:
        problem += area[crop.name] <= MAX_FEDDAN_PER_CROP, f"rotation_{crop.name}"

    wheat = next((c for c in crops if c.name == "wheat"), None)
    if wheat is not None:
        problem += area["wheat"] >= MIN_WHEAT_FEDDAN, "staple_wheat"

    legume_area = pulp.lpSum(area[c.name] for c in crops if c.group == "legume")
    problem += legume_area >= MIN_LEGUME_FEDDAN, "rotation_legume"

    problem.solve(pulp.PULP_CBC_CMD(msg=False))

    plan = Plan(
        risk_weight=risk_weight,
        allocation={name: round(var.value() or 0.0, 4) for name, var in area.items()},
        status=pulp.LpStatus[problem.status],
    )
    if plan.status != "Optimal":
        return plan

    by_name = {crop.name: crop for crop in crops}
    plan.profit = round(
        sum(by_name[n].profit * a for n, a in plan.allocation.items()), 2
    )
    plan.risk = round(sum(by_name[n].risk * a for n, a in plan.allocation.items()), 2)
    plan.objective = round(plan.profit - risk_weight * plan.risk, 2)
    plan.land_used = round(sum(plan.allocation.values()), 4)
    plan.budget_used = round(
        sum(by_name[n].cost * a for n, a in plan.allocation.items()), 2
    )
    plan.water_used = round(
        sum(by_name[n].water * a for n, a in plan.allocation.items()), 2
    )

    if abs(plan.land_used - LAND_FEDDAN) < 1e-6:
        plan.binding.append("land")
    if abs(plan.budget_used - BUDGET_EGP) < 1.0:
        plan.binding.append("budget")
    if abs(plan.water_used - WATER_M3) < 1.0:
        plan.binding.append("water")
    return plan


def describe(plan: Plan) -> str:
    lines = [
        f"Risk weight: {plan.risk_weight}",
        f"Solver status: {plan.status}",
        "",
        f"{'crop':<10}{'feddans':>10}",
    ]
    for name, feddan in plan.allocation.items():
        lines.append(f"{name:<10}{feddan:>10.1f}")
    lines += [
        "",
        f"Land used:   {plan.land_used:>12,.1f} of {LAND_FEDDAN:,} feddans",
        f"Budget used: {plan.budget_used:>12,.0f} of {BUDGET_EGP:,} EGP",
        f"Water used:  {plan.water_used:>12,.0f} of {WATER_M3:,} m3",
        f"Profit:      {plan.profit:>12,.0f} EGP",
        f"Risk:        {plan.risk:>12,.0f} EGP",
        f"Objective:   {plan.objective:>12,.0f} EGP",
        f"Binding:     {', '.join(plan.binding) or 'none'}",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(describe(solve(load_crops())))
