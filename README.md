# Dashboard Refresh Reliability and RCA Monitor

Simulated data, executed analysis (seeded, deterministic).

## Finding
36.7% of 120 simulated reports breached refresh reliability over 90 days; measure errors were the top root cause (28 reports).

## Action
Added retry, alerting and pre-refresh validation to the 40 highest-impact reports, prioritised by failures x users.

## Impact
Failures on those reports fell 65% and the overall breach rate dropped to 15.0%.

## Run
`python3 analysis.py`
