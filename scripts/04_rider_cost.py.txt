"""What does a rider pay on an average CBD trip, before and after Jan 5, 2025?

Averages every fee column of the raw HVFHV records over trips that touch the CBD
(pickup or drop-off in a CBD zone, see 01_aggregate.py), by season and window.
Windows match 03_estimates.py: before = Nov 1 - Dec 19, after = Jan 6 - Feb 28.
Also reports how many CBD trips actually paid the new cbd_congestion_fee.
Outputs: output/rider_cost.csv
         output/rider_cost_by_company.csv  (same, by company and month: Lyft credited riders
                                            the fee through Jan 31, 2025)
"""
import pathlib
import duckdb

root = pathlib.Path(__file__).resolve().parents[1]
data, out = root / "data", root / "output"
con = duckdb.connect()
con.sql(f"create view trips as select * from read_parquet('{data}/fhvhv_tripdata_*.parquet', union_by_name=true)")
con.sql(f"create table cbd as select * from read_csv('{out}/cbd_zones.csv')")

con.sql("""
  create view t as (
    select pickup_datetime,
      case when pickup_datetime >= '2024-11-01' then '2024-25' else '2023-24' end season,
      case when month(pickup_datetime) in (11, 12) then 'before' else 'after' end win,
      base_passenger_fare, tolls, bcf, sales_tax, congestion_surcharge, airport_fee,
      coalesce(cbd_congestion_fee, 0) cbd_fee, tips, driver_pay,
      month(pickup_datetime) mon,
      case hvfhs_license_num when 'HV0003' then 'Uber' when 'HV0005' then 'Lyft'
           else hvfhs_license_num end company
    from trips
    where (PULocationID in (select zone from cbd) or DOLocationID in (select zone from cbd))
      and ((strftime(pickup_datetime, '%m-%d') between '11-01' and '12-19')
        or (strftime(pickup_datetime, '%m-%d') between '01-06' and '02-28'))
      and base_passenger_fare > 0
  )
""")
res = con.sql("""
  select season, win, count(*) trips,
    avg(base_passenger_fare) base_fare, avg(tolls) tolls, avg(bcf) black_car_fund,
    avg(sales_tax) sales_tax, avg(congestion_surcharge) congestion_surcharge,
    avg(coalesce(airport_fee, 0)) airport_fee, avg(cbd_fee) cbd_fee, avg(tips) tips,
    avg(driver_pay) driver_pay,
    avg((cbd_fee > 0)::int) share_paying_cbd_fee,
    sum(cbd_fee) total_cbd_fee
  from t group by all order by season, win desc
""").df()
res.to_csv(out / "rider_cost.csv", index=False)
print(res.T)

by_co = con.sql("""
  select season, mon as month, company, count(*) trips,
    avg(base_passenger_fare) base_fare, avg(cbd_fee) cbd_fee,
    avg((cbd_fee > 0)::int) share_paying_cbd_fee, sum(cbd_fee) total_cbd_fee
  from t group by season, mon, company order by season, (mon + 9) % 12, company
""").df()
by_co.to_csv(out / "rider_cost_by_company.csv", index=False)
print(by_co)
