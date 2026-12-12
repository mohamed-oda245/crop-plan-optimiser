# Crop plan optimiser

A linear program that decides how many feddans of each of five crops to plant when land, money, water and rotation all have a limit, and when risk has a price.

50 feddans. Five crops. One season. The model picks the mix that makes the most money minus a penalty for the risk it carries, and shows what a more cautious farmer would plant instead.

![The plan at risk weight 0.5](figures/plan.svg)

## The result

At a risk weight of 0.5, `python -m src.results_table` prints this block:

| crop | feddans | profit per feddan (EGP) | profit (EGP) |
| --- | --- | --- | --- |
| wheat | 8 | 12,800 | 102,400 |
| rice | 7 | 24,000 | 168,000 |
| clover | 5 | 18,200 | 91,000 |
| tomato | 15 | 45,000 | 675,000 |
| potato | 15 | 50,000 | 750,000 |

| | used | limit |
| --- | --- | --- |
| land | 50 feddans | 50 |
| budget | 2,197,000 EGP | 2,400,000 |
| water | 282,600 m3 | 320,000 |

Expected profit 1,786,400 EGP. Risk carried 898,180 EGP. Binding limit: land.

Land is the limit that binds: every feddan is planted, and the budget and the water are not used up.

## What the risk weight does

![Profit against risk as the weight rises](figures/tradeoff.svg)

The same command prints the whole table:

| risk weight | profit (EGP) | risk (EGP) | plan |
| --- | --- | --- | --- |
| 0 | 1,786,400 | 898,180 | wheat 8, rice 7, clover 5, tomato 15, potato 15 |
| 0.5 | 1,786,400 | 898,180 | wheat 8, rice 7, clover 5, tomato 15, potato 15 |
| 1 | 1,786,400 | 898,180 | wheat 8, rice 7, clover 5, tomato 15, potato 15 |
| 1.2 | 1,430,800 | 566,660 | wheat 8, rice 15, clover 12, potato 15 |
| 1.5 | 926,200 | 212,780 | wheat 8, maize 12, rice 15, clover 15 |
| 2 | 926,200 | 212,780 | wheat 8, maize 12, rice 15, clover 15 |
| 3 | 904,500 | 202,875 | wheat 15, maize 5, rice 15, clover 15 |

From the 0.5 plan to the 1.5 plan: 48% less profit and 76% less risk.

Two things come out of that table. The plan barely moves between a weight of 0 and 1, because the 15 feddan rotation cap already holds the two vegetable crops down: below a weight of about 1.2 the caps, not the risk weight, are what control the risk. Past that weight the vegetables stop paying for the risk they carry, and the plan moves to rice, clover, maize and wheat, at the cost the last line of the block states. A farmer who cannot absorb a bad year should be in the second plan, not the first.

## Run it

```bash
python -m pip install -r requirements.txt
python -m src.optimise                       # solve at the default weight and print the plan
python -m src.results_table                   # print the results block above, exactly as it appears
python -m unittest discover -s tests -t .    # 13 checks
python -m src.make_figures                   # redraw the two figures (standard library only)
```

The notebook, `crop_plan_optimiser.ipynb`, walks through the model and runs the same code. It opens in Colab or Jupyter.

## The model

Decision variable: `area[c]`, feddans of crop `c`, continuous and non-negative.

Maximise `sum over crops of (profit[c] - risk_weight * risk[c]) * area[c]`, where `profit[c]` is tonnes per feddan times price minus cost per feddan, and `risk[c]` is the spread of that profit per feddan.

Subject to: total area at most 50 feddans; total cost at most 2,400,000 EGP; total water at most 320,000 m3; no crop over 15 feddans; at least 8 feddans of wheat; at least 5 feddans of clover.

Solved with PuLP and the CBC solver. `src/optimise.py` holds the model, `tests/test_optimise.py` checks every limit and checks that raising the risk weight really does buy less risk, and `src/make_figures.py` draws the two figures as SVG with nothing but the standard library.

## What it does not do

- **The data is illustrative.** Every figure in `data/crop_data.csv` was set by hand for the exercise. Nothing was collected from a farm or a price series. `data/assumptions.md` lists each number and how it was chosen.
- The risk term is a linear spread per feddan. It is not a variance, not a covariance between crops, and not a probability of loss.
- Land is one pool. Real fields differ in soil, water access and distance.
- One season, no succession planting, no storage, no price timing.
- Wheat, maize and rice each take their own rotation slot, which is stricter than a real rotation needs.

Swap in real figures by replacing `crop_data.csv` and the constants at the top of `src/optimise.py`. Nothing else changes.

## Where it comes from

The model was built as the prescriptive-analytics part of a final-year university group project on agriculture, and is published here on its own with the exercise's illustrative data. No team material, no supervisor material and no real farm data is included.
