# Did Congestion Pricing Change NYC Ride-Hail?

STAT GR5702 (Fall 2026) final project, Project 38: Jianyi Hou (jh5297), Jie Zhang (jz3382).

On January 5, 2025 New York started charging a $1.50 fee on every Uber/Lyft trip that starts, ends or
passes through Manhattan south of 60th Street (the Central Business District, CBD). We ask whether
ride-hail trips, wait times, fares and driver pay in the CBD changed.

**Findings.** The drop in CBD trips after January 5 (−7.9% relative to outer-borough trips) is almost
the same as the normal winter drop a year earlier (−7.5%, no fee). Adjusted for that seasonal pattern,
the estimated effect on trips is −0.3% (95% CI −5.2% to +4.9%), and fares, driver pay and wait times
also show no significant change. Riders did pay the fee (99% of CBD trips, $18.4M in Jan 6–Feb 28),
but it was about 4% of an average $40 trip and smaller than the usual winter fall in base fares.

Slides: `slides/slides.pdf`.

## Data

- **NYC TLC High-Volume For-Hire Vehicle (HVFHV) trip records**, monthly Parquet files from the TLC
  trip record page: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
  (also on NYC Open Data). One row per Uber or Lyft trip.
  We use `fhvhv_tripdata_2023-11` to `2024-02` and `fhvhv_tripdata_2024-11` to `2025-02`
  (8 files, about 160 million trips, 3.9 GB). Put them in `data/`. They are not in this repo.
- **Taxi Zone Lookup** (`taxi_zone_lookup.csv`), same page, also in `data/`.

## How to run

```bash
python3 -m venv ~/.venvs/edav          # a venv path cannot contain ":" so keep it outside this folder
~/.venvs/edav/bin/pip install -r requirements.txt
~/.venvs/edav/bin/python scripts/01_aggregate.py      # raw trips -> output/daily_by_group.csv, output/cbd_zones.csv
~/.venvs/edav/bin/python scripts/02_figures.py        # proposal figures (fig1-fig3)
~/.venvs/edav/bin/python scripts/03_estimates.py      # -> output/estimates.csv
~/.venvs/edav/bin/python scripts/04_rider_cost.py     # raw trips -> output/rider_cost.csv
~/.venvs/edav/bin/python scripts/05_final_figures.py  # -> output/fig_A, fig_B, fig_C
cd slides && pdflatex slides.tex                       # -> slides/slides.pdf
```

`01` and `04` read the raw Parquet files with DuckDB (about 5–30 seconds each on a laptop).

## Which file makes what

| Slide | Figure / number | Made by | From |
|---|---|---|---|
| 2 | 160 million trips, 38 CBD zones | `01_aggregate.py` | raw trips |
| 3 | `output/fig_A_seasonal.png`, −7.9% / −7.5% | `05_final_figures.py`, `03_estimates.py` | `daily_by_group.csv` |
| 4 | `output/fig_B_effects.png`, −0.3% and CIs | `05_final_figures.py`, `03_estimates.py` | `estimates.csv` |
| 5 | `output/fig_C_rider_cost.png`, 99%, $18.4M, −$5.31 | `05_final_figures.py`, `04_rider_cost.py` | `rider_cost.csv` |
| proposal | `output/fig1_trips.png`, `fig2_wait.png`, `fig3_driver_pay.png` | `02_figures.py` | `daily_by_group.csv` |

## Cleaning and definitions

- **CBD zones from the data, not a map.** A taxi zone counts as CBD if more than 90% of its pickups
  after Jan 6, 2025 paid `cbd_congestion_fee` (and it had over 100 pickups). This gives 38 Manhattan
  zones; all are above 95% and the next zone is 69%, so the cutoff is sharp.
- **Trip groups.** `cbd` = pickup or drop-off in a CBD zone. `outer` = both ends in Brooklyn, Queens,
  Bronx or Staten Island (our comparison group). `other` = everything else (e.g. upper Manhattan,
  airports).
- **Wait time** = request to pickup, in minutes. Lyft's `on_scene_datetime` is 99.7% missing, so we do
  not use it. Waits outside 0–60 minutes are dropped.
- **Schema.** `cbd_congestion_fee` only exists from 2025, so files are read with `union_by_name=true`
  (the column is empty before 2025).
- **Time windows.** Before = Nov 1–Dec 19, after = Jan 6–Feb 28, in both seasons. Dec 20–Jan 5
  (holidays) and Thanksgiving week (Wed–Sun) are dropped. 2023-24 dates are shifted by 366 days in
  the plots so the same calendar dates line up.
- **Effect estimate (`03_estimates.py`).** For each day, y = log(CBD trips / outer trips) (or the
  same ratio for fare and pay per trip; for waits, the CBD minus outer difference in minutes).
  OLS: `y ~ policy_season * after + day_of_week`. The `policy_season:after` coefficient is the
  change from before to after in 2024-25 minus the same change in 2023-24 (a difference-in-differences
  that also removes the normal seasonal swing). Standard errors are Newey-West with 7 lags, because
  nearby days are correlated. 196 days.
- **Rider cost (`04_rider_cost.py`).** Average of each fee column per CBD trip with a positive base
  fare. "Tolls, taxes, other fees" = tolls + black car fund + sales tax + airport fee. Tips excluded.

## AI use

We used Claude (Anthropic) to help write and debug the DuckDB, regression and plotting code and to
draft slide wording. The question, comparison design and final choices are ours, and we checked the
numbers against the data.
