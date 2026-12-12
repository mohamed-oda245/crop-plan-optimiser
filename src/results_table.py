"""Print the README's results block, computed from the model.

The README used to carry numbers copied by hand from an earlier run, which is a
claim nobody can check. This prints the same block from the data and the solver,
so every figure in it can be reproduced with one command:

    python -m src.results_table

The risk weights below are the ones the README discusses. Everything else in the
block, including the percentages, is computed here rather than typed.
"""

from __future__ import annotations

from .optimise import (
    BUDGET_EGP,
    LAND_FEDDAN,
    WATER_M3,
    Plan,
    load_crops,
    solve,
)

BASE_WEIGHT = 0.5
WEIGHTS = [0, 0.5, 1, 1.2, 1.5, 2, 3]


def money(value: float) -> str:
    return f"{value:,.0f}"


def feddan(value: float) -> str:
    return f"{value:,.0f}" if abs(value - round(value)) < 1e-9 else f"{value:,.1f}"


def plan_rows(plan: Plan, crops) -> list[str]:
    by_name = {c.name: c for c in crops}
    rows = ["| crop | feddans | profit per feddan (EGP) | profit (EGP) |", "| --- | --- | --- | --- |"]
    for name, area in plan.allocation.items():
        if area <= 0:
            continue
        crop = by_name[name]
        rows.append(
            f"| {name} | {feddan(area)} | {money(crop.profit)} | {money(crop.profit * area)} |"
        )
    return rows


def resource_rows(plan: Plan) -> list[str]:
    return [
        "| | used | limit |",
        "| --- | --- | --- |",
        f"| land | {feddan(plan.land_used)} feddans | {LAND_FEDDAN:,} |",
        f"| budget | {money(plan.budget_used)} EGP | {BUDGET_EGP:,} |",
        f"| water | {money(plan.water_used)} m3 | {WATER_M3:,} |",
    ]


def tradeoff_rows(plans: list[Plan]) -> list[str]:
    rows = ["| risk weight | profit (EGP) | risk (EGP) | plan |", "| --- | --- | --- | --- |"]
    for plan in plans:
        allocation = ", ".join(
            f"{name} {feddan(area)}" for name, area in plan.allocation.items() if area > 0
        )
        weight = f"{plan.risk_weight:g}"
        rows.append(f"| {weight} | {money(plan.profit)} | {money(plan.risk)} | {allocation} |")
    return rows


def main() -> None:
    crops = load_crops()
    base = solve(crops, BASE_WEIGHT)
    plans = [solve(crops, w) for w in WEIGHTS]
    cautious = next(p for p in plans if abs(p.risk_weight - 1.5) < 1e-9)

    profit_drop = round(100 * (base.profit - cautious.profit) / base.profit)
    risk_drop = round(100 * (base.risk - cautious.risk) / base.risk)

    out: list[str] = []
    out += plan_rows(base, crops)
    out.append("")
    out += resource_rows(base)
    out.append("")
    out.append(
        f"Expected profit {money(base.profit)} EGP. Risk carried {money(base.risk)} EGP. "
        f"Binding limit: {', '.join(base.binding) or 'none'}."
    )
    out.append("")
    out += tradeoff_rows(plans)
    out.append("")
    out.append(
        f"From the {BASE_WEIGHT:g} plan to the 1.5 plan: {profit_drop}% less profit and "
        f"{risk_drop}% less risk."
    )
    print("\n".join(out))


if __name__ == "__main__":
    main()
