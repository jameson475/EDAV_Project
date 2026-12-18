"""Aggregate NYC TLC High-Volume FHV trips (Uber/Lyft) to a daily table by trip group.

CBD zones are identified from the data: taxi zones where >90% of pickups after
Jan 6, 2025 were charged the cbd_congestion_fee.
Groups:
  cbd   = pickup or dropoff in a CBD zone
  outer = pickup and dropoff both in Brooklyn, Queens, Bronx or Staten Island.
          JFK (zone 132) and LaGuardia (138) are in Queens in the zone lookup, so
          outer-borough airport trips ARE in this group in the main table.
  other = everything else (e.g., Upper Manhattan, Newark airport, Manhattan <-> outer trips
          that do not touch the CBD)

Outputs (all in output/):
  cbd_zones.csv                 the 38 CBD zones
  daily_by_group.csv            main table (used by every later script)
  daily_by_group_company.csv    same, split by company (Uber / Lyft), for the Lyft fee-credit check
  daily_by_group_noairport.csv  same as main, but JFK/LGA trips moved from outer to other (robustness)
  data_quality.csv              share of trips missing on_scene_datetime, by company
"""
import duckdb, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
data, out = root / "data", root / "output"
con = duckdb.connect()
con.sql(f"create view trips as select * from read_parquet('{data}/fhvhv_tripdata_*.parquet', union_by_name=true)")
con.sql(f"create table zones as select * from read_csv('{data}/taxi_zone_lookup.csv')")

WINDOW = """((pickup_datetime >= '2023-11-01' and pickup_datetime < '2024-03-01')
          or (pickup_datetime >= '2024-11-01' and pickup_datetime < '2025-03-01'))"""
COMPANY = """case hvfhs_license_num when 'HV0003' then 'Uber' when 'HV0005' then 'Lyft'
             else hvfhs_license_num end"""
OUTER = "('Brooklyn','Queens','Bronx','Staten Island')"
AIRPORTS = "(132, 138)"  # JFK, LaGuardia

cbd = con.sql("""
  select PULocationID zone from trips
  where pickup_datetime >= '2025-01-06' and pickup_datetime < '2025-03-01'
  group by 1 having count(*) > 100 and avg((cbd_congestion_fee > 0)::int) > 0.9
  order by 1
""").df()
cbd.to_csv(out / "cbd_zones.csv", index=False)
print("CBD zones:", len(cbd))
con.register("cbd", cbd)

# on_scene_datetime: 99.7% missing for Lyft, complete for Uber (see output/data_quality.csv)
quality = con.sql(f"""
  select {COMPANY} company, count(*) trips,
    avg((on_scene_datetime is null)::int) share_missing_on_scene,
    avg((date_diff('second', request_datetime, pickup_datetime) / 60.0 not between 0 and 60)::int)
      share_wait_outside_0_60
  from trips where {WINDOW} group by all order by 1
""").df()
quality.to_csv(out / "data_quality.csv", index=False)
print(quality)


def aggregate(by_company=False, outer_excludes_airports=False):
    no_air = (f"and pu_zone not in {AIRPORTS} and do_zone not in {AIRPORTS}"
              if outer_excludes_airports else "")
    company = "company," if by_company else ""
    return con.sql(f"""
  with t as (
    select cast(pickup_datetime as date) d, {COMPANY} company,
      PULocationID pu_zone, DOLocationID do_zone,
      PULocationID in (select zone from cbd) or DOLocationID in (select zone from cbd) touches_cbd,
      pz.Borough pb, dz.Borough db,
      date_diff('second', request_datetime, pickup_datetime) / 60.0 wait_min,
      base_passenger_fare fare, driver_pay, tips, cbd_congestion_fee fee, trip_miles
    from trips
    left join zones pz on PULocationID = pz.LocationID
    left join zones dz on DOLocationID = dz.LocationID
    where {WINDOW}
  )
  select d, {company}
    case when touches_cbd then 'cbd'
         when pb in {OUTER} and db in {OUTER} {no_air} then 'outer'
         else 'other' end grp,
    count(*) trips,
    avg(wait_min) filter (where wait_min between 0 and 60) mean_wait,
    median(wait_min) filter (where wait_min between 0 and 60) median_wait,
    sum(fare) fare, sum(driver_pay) driver_pay, sum(tips) tips, sum(fee) fee, sum(trip_miles) miles
  from t group by all order by all
""").df()


daily = aggregate()
daily.to_csv(out / "daily_by_group.csv", index=False)
print(daily.groupby("grp").trips.sum())

by_co = aggregate(by_company=True)
by_co.to_csv(out / "daily_by_group_company.csv", index=False)
print(by_co.groupby(["company", "grp"]).trips.sum())

no_air = aggregate(outer_excludes_airports=True)
no_air.to_csv(out / "daily_by_group_noairport.csv", index=False)
print(no_air.groupby("grp").trips.sum())
