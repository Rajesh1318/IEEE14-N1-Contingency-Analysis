TECHNICAL REPORT - Original placeholder study followed by PGLib-rated screening and addenda.

IEEE 14-BUS N-1 LINE-OUTAGE STUDY
=================================
A steady-state screening study using pandapower case14 and Newton-Raphson.
Each in-service line is removed in turn from a copy of the base network.
Unsupplied buses are recorded; the remaining supplied network is solved.
Checks: 0.95-1.05 p.u. voltage, 100% loading, and MW losses.
A converged case may still contain unsupplied buses; missing is not zero.
Ranking prioritizes unsupplied count, then non-convergence, then severity.
Severity = sum(voltage excess)/0.05 + sum(loading excess %)/100.
The score is illustrative, not a standardized security index.
Case ratings may be placeholders; verify limits before interpreting loading.

RUN AND OUTPUTS
Open ieee14_n1_study.py in IDLE and press F5. Python and pandapower are required.
Results are written to ieee14_n1_results beside the script.
Open voltage_heatmap.html in a browser. The CSV files provide detailed results.
Bus labels are 1-14; line indices are pandapower's zero-based indices.
The study removes one line at a time, not transformers or generators.
This is a steady-state screening exercise, not an operational security assessment.
It excludes protection, dynamics, corrective switching and redispatch.

OBSERVED RUN
All 15 line outages converged; none had unsupplied buses.
Rank 1: L11 (9-14), 0.9969-1.0900 pu, 8 violations, score 2.360.
The base case already exceeds 1.05 pu; violations are not all caused by outages.

RATING CHECK (31 Dec 2026)
The installed case14 line limits are 42.339 kA at 135 kV and 27479.652 kA at 0.208 kV, both equivalent to about 9900 MVA at nominal voltage.
MATPOWER 4.1 case14 lists rateA = 9900 MVA for every branch. The University of Washington archive explicitly says the original 14-bus case has no line limits.
These are placeholder-scale values, not verified physical thermal capacities. Do not interpret the thermal loading or its severity contribution as a security result. Supply defensible per-line ratings and rerun.
UW archive: https://labs.ece.uw.edu/pstca/pf14/pg_tca14bus.htm
MATPOWER case14: https://matpower.org/docs/ref/matpower4.1/case14.html
pandapower case data: https://github.com/e2nIEE/pandapower/blob/develop/pandapower/networks/power_system_test_case_jsons/case14.json
The five case transformers also have sn_mva = 9900 MVA. Their loading enters the severity score although transformer outages are not screened. Verify transformer ratings too before rerunning.

PGLIB-RATED RERUN (31 Dec 2026)
Script: ieee14_n1_pglib_ratings.py. Outputs: ieee14_n1_pglib_results.
Rate A values (MVA) are from PGLib-OPF v23.07 case14_ieee:
https://github.com/power-grid-lib/pglib-opf/blob/master/pglib_opf_case14_ieee.m
These are synthetic benchmark limits, not verified physical thermal ratings.
The source notes missing branch-flow statistical data, a max-current fallback and replacement of 9900 limits.
Ratings are matched by bus pair to 15 lines and 5 transformers; only lines are outaged.
Loading is 100 times the larger endpoint apparent power divided by Rate A.
Only the ratings are borrowed; the power-flow model and dispatch remain pandapower case14.
This is a hybrid screening study, not a full PGLib operating case.
All 15 line outages converged, with no unsupplied buses.
Rank 1: L0 (1-2 outage); 6 voltage violations, maximum rated loading 206.03%, one overload, score 2.678.
Rank 2: L11 (9-14 outage), maximum loading 59.47%, score 2.360.
Scores are heuristic. Voltage violations include pre-existing base-case overvoltages.
In base exports, use rateA_loading_percent; original loading_percent uses placeholder limits.
The line_loading_percent.csv matrix and ranking use the PGLib Rate A comparison.
For the L0 outage, surviving line L1 (1-5) reaches 206.03% of its benchmark Rate A.
To rerun, open ieee14_n1_pglib_ratings.py in IDLE and press F5.

TECHNICAL REPORT ADDENDUM - 31 December 2026

INITIAL CONSISTENCY CHECKS
Base Vm versus MATPOWER 4.1 case14 bus data, both rounded to 3 decimals: bus 4 1.018 vs 1.019, bus 9 1.056 vs 1.056, bus 14 1.036 vs 1.036 pu.
The reference values are case inputs; this is a coarse consistency check, not independent solver validation. Bus 4 differs by 0.001 when rounded.
Dashboard 1-2 selection agrees with the ranking and matrix: L0 is OUT and L1 is 206.03%. This is an internal consistency check.

MATPOWER 8.1 CROSS-VALIDATION
Python and MATPOWER agreed within numerical tolerance on losses, voltage extrema, peak loading and severity for all 15 line outages.
Convergence, violation counts, critical branches and rankings matched. The three corrective scenarios also agreed on the reported metrics.
No reactive limit became binding after redispatch, so these cases did not test PV-to-PQ switching.
The PGLib ratings are synthetic benchmarks. Physical equipment ratings remain unverified.
See Validation/IEEE14_Validation_Report.pdf and Validation/Results/.

ILLUSTRATIVE CORRECTIVE STUDIES
In the original IEEE 14-bus system, bus 3 has a synchronous condenser. It cannot supply 50 MW of sustained active power. The corrective cases assume a dispatchable generator at bus 3. The base case and all 15 outage screenings keep its active output at 0 MW.
For the 1-2 outage, redispatch to bus 2 = 140 MW and bus 3 = 50 MW was tested.
Without Q limits, line 1-5 loading fell from 206.03% to 58.70%, but voltage violations rose from 6 to 9.
The pre-redispatch Q-limited solve did not converge, even at 100 iterations; this is not proof of infeasibility.
With Q limits, the post-redispatch solve converged.
Setting targets at buses 1, 6 and 8 to 1.04 pu yielded 1.005-1.045 pu and no voltage violations.
Maximum branch loading was 58.86%, with no overloads; P/Q bound post-checks passed.
These are synthetic-rating demonstrations, not validated operating remedies.
Details: ieee14_voltage_control.py and ieee14_voltage_control_results/.

ARTIFACTS
Open ieee14_dashboard.html for the interactive explorer and ieee14_topology.svg for the schematic.
Regenerate the explorer with ieee14_dashboard.py after the PGLib-rated study.
Regenerate the schematic with ieee14_topology.py.

MATPOWER reference: https://matpower.org/docs/ref/matpower4.1/case14.html
