"""Draw the two figures as SVG, using only the standard library.

The drawing functions take plain numbers, so they can be used on a saved plan
without importing the solver. Run `python -m src.make_figures` to redraw both
figures from a fresh solve.
"""

from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures"
INK = "#1f2933"
MUTED = "#7b8794"
GRID = "#e4e7eb"
ACCENT = "#0f766e"


def _bar_figure(path: Path, allocation: dict[str, float], profit: float, risk_weight: float) -> None:
    rows = sorted(((n, a) for n, a in allocation.items() if a > 0.01), key=lambda r: r[1])
    width, height = 720, 360
    left, right, top = 110, 60, 56
    plot_w = width - left - right
    bar_h = 34
    gap = 14
    bottom = top + len(rows) * (bar_h + gap)
    top_value = max(a for _, a in rows)
    scale = plot_w / (top_value * 1.15)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Feddans planted per crop">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="24" y="30" font-family="Helvetica, Arial, sans-serif" font-size="15" fill="{INK}">'
        f'Plan at risk weight {risk_weight:g}: {sum(allocation.values()):.0f} feddans, {profit:,.0f} EGP expected profit</text>',
    ]
    for i, (name, feddan) in enumerate(rows):
        y = top + i * (bar_h + gap)
        parts.append(
            f'<text x="{left - 14}" y="{y + bar_h / 2 + 5}" text-anchor="end" '
            f'font-family="Helvetica, Arial, sans-serif" font-size="14" fill="{INK}">{name}</text>'
        )
        parts.append(
            f'<rect x="{left}" y="{y}" width="{feddan * scale:.1f}" height="{bar_h}" fill="{ACCENT}" rx="2"/>'
        )
        parts.append(
            f'<text x="{left + feddan * scale + 10:.1f}" y="{y + bar_h / 2 + 5}" '
            f'font-family="Helvetica, Arial, sans-serif" font-size="13" fill="{INK}">{feddan:.0f}</text>'
        )
    parts.append(
        f'<line x1="{left}" y1="{bottom + 4}" x2="{left + plot_w}" y2="{bottom + 4}" stroke="{GRID}"/>'
    )
    parts.append(
        f'<text x="{left}" y="{bottom + 26}" font-family="Helvetica, Arial, sans-serif" font-size="12" '
        f'fill="{MUTED}">feddans planted, out of 50</text>'
    )
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _tradeoff_figure(path: Path, points: list[tuple[float, float, float]]) -> None:
    """points: (risk_weight, profit, risk) for each weight, in ascending weight."""
    width, height = 720, 400
    left, right, top, bottom = 92, 150, 56, 70
    plot_w, plot_h = width - left - right, height - top - bottom
    profits = [p for _, p, _ in points]
    risks = [r for _, _, r in points]
    p_lo, p_hi = min(profits) * 0.95, max(profits) * 1.04
    r_lo, r_hi = min(risks) * 0.9, max(risks) * 1.05

    def x(risk: float) -> float:
        return left + (risk - r_lo) / (r_hi - r_lo) * plot_w

    def y(profit: float) -> float:
        return top + plot_h - (profit - p_lo) / (p_hi - p_lo) * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Profit against risk as the risk weight rises">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="24" y="30" font-family="Helvetica, Arial, sans-serif" font-size="15" fill="{INK}">'
        f'What each step up in the risk weight costs in profit</text>',
    ]
    for step in range(5):
        value = p_lo + (p_hi - p_lo) * step / 4
        yy = y(value)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{left + plot_w}" y2="{yy:.1f}" stroke="{GRID}"/>')
        parts.append(
            f'<text x="{left - 10}" y="{yy + 4:.1f}" text-anchor="end" font-family="Helvetica, Arial, sans-serif" '
            f'font-size="11" fill="{MUTED}">{value / 1e6:.2f}M</text>'
        )
    for step in range(5):
        value = r_lo + (r_hi - r_lo) * step / 4
        xx = x(value)
        parts.append(
            f'<text x="{xx:.1f}" y="{top + plot_h + 20}" text-anchor="middle" '
            f'font-family="Helvetica, Arial, sans-serif" font-size="11" fill="{MUTED}">{value / 1e6:.2f}M</text>'
        )
    path_d = " ".join(
        ("M" if i == 0 else "L") + f"{x(risk):.1f} {y(profit):.1f}"
        for i, (_, profit, risk) in enumerate(points)
    )
    parts.append(f'<path d="{path_d}" fill="none" stroke="{GRID}" stroke-width="2"/>')
    seen: dict[tuple[float, float], list[float]] = {}
    for weight, profit, risk in points:
        seen.setdefault((profit, risk), []).append(weight)
    for i, ((profit, risk), weights) in enumerate(seen.items()):
        cx, cy = x(risk), y(profit)
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{ACCENT}"/>')
        label = f"lambda={weights[0]:g}" if len(weights) == 1 else f"lambda={weights[0]:g} to {weights[-1]:g}"
        dx, dy = ((12, -14), (12, 22), (12, -16), (58, 6))[i % 4]
        parts.append(
            f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" font-family="Helvetica, Arial, sans-serif" '
            f'font-size="11" fill="{INK}">{label}</text>'
        )
    parts.append(
        f'<text x="{left}" y="{height - 16}" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="{MUTED}">'
        f'risk carried, EGP (x) against expected profit, EGP (y)</text>'
    )
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> None:
    from src.optimise import load_crops, solve

    FIGURES.mkdir(exist_ok=True)
    crops = load_crops()
    plan = solve(crops, risk_weight=0.5)
    _bar_figure(FIGURES / "plan.svg", plan.allocation, plan.profit, 0.5)

    points = []
    for weight in (0.0, 0.5, 1.0, 1.2, 1.5, 2.0, 3.0):
        solved = solve(crops, risk_weight=weight)
        points.append((weight, solved.profit, solved.risk))
    _tradeoff_figure(FIGURES / "tradeoff.svg", points)
    print("wrote", FIGURES / "plan.svg")
    print("wrote", FIGURES / "tradeoff.svg")


if __name__ == "__main__":
    main()
