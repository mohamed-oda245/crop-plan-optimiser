# The numbers, and where they come from

Every figure in `crop_data.csv` is an **assumption set by hand for this exercise**. None of it was collected from a farm, a co-operative or a ministry report, and none of it should be read as a market forecast.

| column | meaning | how it was set |
| --- | --- | --- |
| `yield_t_per_feddan` | tonnes harvested per feddan | chosen to sit in a plausible range for each crop in the Nile Delta |
| `price_egp_per_t` | farm-gate price in EGP per tonne | chosen round figures, not taken from a price series |
| `cost_egp_per_feddan` | seed, fertiliser, labour, irrigation, machinery | chosen to leave a plausible margin over the price |
| `water_m3_per_feddan` | irrigation water per feddan over the season | chosen so the cereals and the vegetables differ in the right direction |
| `risk_egp_per_feddan` | spread of profit around its mean | set as a share of gross margin: 20% for wheat and clover, 25% for maize and rice, 55% for potato, 60% for tomato |

The risk column is the one worth arguing about. It is a **linear spread per feddan**, not a variance and not a probability of loss. The percentages were picked to reflect that open-field vegetables move far more in price than cereals; they are not estimated from price history.

## The limits

| limit | value | why |
| --- | --- | --- |
| land | 50 feddans | the size of the farm in the exercise |
| budget | 2,400,000 EGP | about 48,000 EGP per feddan on average, which the crop mix can just about use |
| water | 320,000 m3 | 6,400 m3 per feddan on average, so a water-heavy mix would hit the limit |
| cap per crop | 15 feddans | rotation: no crop takes more than 30% of the land |
| minimum wheat | 8 feddans | a staple requirement kept in the plan |
| minimum clover | 5 feddans | keeps the legume in the rotation |

To use real data, replace `crop_data.csv` and the constants at the top of `src/optimise.py`. Nothing else changes.
