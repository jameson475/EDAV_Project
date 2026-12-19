# Talk script and Q&A prep (not for submission)

Presentation: **Mon 12/21, Block 2 (4:30–5:30 PM ET)**, Google Meet `meet.google.com/uvg-dvjc-cjf`.
Our slot on the signup sheet: 4:50–5:00. Join at 4:30 and stay the full hour, camera on, full name shown.
5 minutes to present (hard stop at 5:30), then 3–5 minutes of questions. Both of us speak.

Suggested split: **Jianyi** slides 1–3 (about 2.5 min), **Jie** slides 4–6 (about 2.5 min); slide 7 shown, not read.

## Script (about 650 words, roughly 5 minutes)

**Slide 1 (Jianyi, 10 s).** Hi, we're Jianyi and Jie, Project 38. We looked at whether New York's
congestion pricing changed Uber and Lyft.

**Slide 2 (Jianyi, 60 s).** On January 5, 2025, New York started charging vehicles that enter
Manhattan below 60th Street. For Uber and Lyft it's a flat $1.50 on every trip that touches the zone.
About a third of all Uber/Lyft trips in the city touch it, so this matters for riders and for
drivers' income. The policy's goal was less traffic, so we asked two things: did people take fewer
trips, and did service get better, meaning shorter waits? We used the TLC's high-volume
for-hire vehicle records, one row per Uber or Lyft trip: 160 million trips over two winters. We
defined the zone from the data itself: the 38 taxi zones where more than 90% of 2025 pickups paid
the fee. Our comparison has two parts. We compare zone trips with trips that stay in the outer
boroughs, which don't pay the fee, and we compare this winter with the winter before, when there
was no fee.

**Slide 3 (Jianyi, 70 s).** This is why the second comparison matters. The y-axis is zone trips per
outer-borough trip, scaled so the November–December average is 100. Red is the winter with the fee,
grey is the winter before, lined up on the same calendar dates. After January 5 the red line drops,
about 8% below its fall level. If we only had the red line, we'd say the fee cut trips by 8%. But
the grey line, with no fee at all, drops by almost exactly the same amount: 7.5%. Manhattan trips
always fall relative to the boroughs after the holidays. Most of the before-and-after change is
just the season.

**Slide 4 (Jie, 70 s).** So we estimated the effect with the season removed. For each measure we
take the before-to-after change in the winter with the fee and subtract the same change in the
winter without it. That's a difference-in-differences. We fit it as a regression on 196 days with
day-of-week controls, and the confidence intervals allow for nearby days being correlated. Every
dot is close to zero, and every interval crosses zero. Trips: −0.3%, with a 95% interval from about
−5% to +5%. Fares and driver pay per trip: small and not significant. The right panel is the
wait-time gap between zone and outer pickups: +0.1 minutes, also zero. So we find no measurable
change in demand or service.

**Slide 5 (Jie, 60 s).** Why didn't demand move? The fee was charged on 99% of zone trips,
$18.4 million in the first eight weeks. But look at the size. Each bar is what an average
zone trip costs before tips. The fee, in red, is $1.49 on a trip of about $40, roughly 4%, and it
sits on top of an existing state congestion surcharge. Meanwhile base fares fall every winter: in
2024-25 the base fare dropped by $5.31 from fall to winter, more than three times the fee. So the
average rider actually paid less in January than in November, even with the fee.

**Slide 6 (Jie, 30 s).** Limitations: two winters give wide intervals, so we can't rule out an effect
of a few percent; the outer boroughs could have been affected too, though on their own they show no
clear change; and Uber and Lyft did not respond the same way, which the averages hide. Next we'd add all of
2023–2025, map zone-level changes to look for trips shifting to just outside the boundary, and split
by hour of day. Bottom line: after a $1.50 fee on a $40 trip, we find no change in
ridership bigger than about 5%, and no significant change in waits or driver pay. Thank you.

**Slide 7.** Leave the AI statement on screen during questions.

## Likely questions (both of us should know these)

**Why compare with outer-borough trips?** They don't pay the fee, and they share citywide shocks like
weather, holidays and app pricing changes. Dividing by them removes those shocks day by day.

**Why also compare with last year?** The zone-vs-outer ratio itself has a strong seasonal pattern
(slide 3). Without last year, the normal post-holiday drop would look like a policy effect.

**How did you define the zone?** From the `cbd_congestion_fee` column, not a map: zones where more
than 90% of 2025 pickups paid. The cutoff is sharp: all 38 zones are above 95%, and the next one is at
69%. A trip "touches" the zone if its pickup or drop-off is in one of them.

**What exactly is the −0.3%?** Regression of daily log(zone trips / outer trips) on season, after,
their interaction and day of week. The interaction coefficient is the effect; we convert it to a
percent. Newey-West standard errors with 7 lags, because neighbouring days are correlated.

**Why log ratios?** So a coefficient reads as a percent change, and the outer-borough trips cancel
out citywide shocks.

**Why are the intervals so wide?** Only two winters and lots of day-to-day noise (weather, events).
So "no effect" means no effect bigger than about ±5%, not proof of exactly zero.

**Why drop Dec 20–Jan 5 and Thanksgiving?** Holiday travel is huge and lands on different weekdays
each year. The policy started right after the holidays, so keeping them would mix the two.

**How did you handle messy or missing data?** Lyft's on-scene timestamp is 99.7% missing (Uber's is
complete), so to measure both companies the same way, wait time is request-to-pickup. We drop waits outside 0–60 minutes. The fee column doesn't
exist before 2025, so we read files with `union_by_name`.

**Why median wait, not mean?** Wait times are right-skewed (a few very long waits); the median is more
stable.

**Why did base fares fall from fall to winter?** Both years show it (about −$3.60 in 2023-24 and
−$5.31 in 2024-25). The likely reasons are less holiday surge pricing and shorter or fewer long
trips in January–February. We did not test this, so present it as a pattern, not a cause.

**Why a stacked bar for rider cost?** The question is about parts of a whole (how big the fee is
compared with the total). The bars share a zero baseline, so totals are easy to compare.

**What surprised you?** How much the naive before/after comparison is just seasonality. Our proposal
found almost the same pattern in the year without the policy.

**What didn't work?** Lyft's on-scene time (mostly missing), and the naive before/after comparison.

**Who paid the fee, riders or drivers?** It is a separate line on the rider's bill, and driver pay per
trip did not change significantly, so it appears to have been passed through to riders. Exception: in January 2025 Lyft gave
riders a $1.50 credit toward a later Lyft or Citi Bike ride for each fee (usable within a week). The trip records still show the fee as charged, so the 99% means "charged".

**Lyft gave riders a credit for the fee in January. Doesn't that change your result?** We re-ran the model with
February only, after the credit ended: the effect on trips is +0.4% (95% CI −5.5% to +6.7%), so the
conclusion is the same. January alone gives −1.0% (−6.6% to +4.9%).

**Did Uber and Lyft respond differently?** Yes, a little. Uber: no change in either month. Lyft: zone
trips rose 7.6% (CI +0.8% to +14.7%) in January, while Lyft gave the credit, and fell 3.6% (not
significant) in February. That fits riders moving to Lyft while repeat rides were cheaper, but it is one of many
estimates, so we call it suggestive. Lyft's zone fares and driver pay per trip also fell about 5–7%
relative to outer trips. Uber has about 74% of trips, so the overall numbers mostly reflect Uber.

**Why isn't the Uber/Lyft split on the slides?** It doesn't change the main answer, and five minutes
only fits three takeaways. It is in the README and `output/estimates_robustness.csv`.

**Where are airport trips?** JFK and LaGuardia are in Queens in the zone lookup, so outer-borough
trips to or from them are in the comparison group; trips between the zone and an airport count as zone
trips. Moving JFK/LGA trips out of the comparison group changes the trip effect from −0.3% to −0.2%.

**Could the fee have changed your control group (spillover)?** We compared outer-borough trips with
the year before on their own: +1.8% (CI −4.2% to +8.1%), no clear change. This check has no comparison
group of its own, so citywide shocks are not removed; it is a rough check. Outer-borough base fares
fell 3.2% more in January 2025 than in January 2024, but not in February, so we don't read much into it.
