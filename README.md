# IEEE 14-bus N−1 contingency analysis

**Rajesh Dahal** · Python / pandapower · MATLAB / MATPOWER 8.1

Opening line **1–2** left line **1–5** as the only path out of bus 1. Its loading rose to **206.03%** of the assigned 128 MVA rating. Redispatch cleared the overload, but nine buses still exceeded 1.05 pu. Adjusting three voltage setpoints brought all 14 buses within the study limits.

[Technical report](IEEE14_Technical_Report.pdf) · [Validation report](Validation/IEEE14_Validation_Report.pdf) · [All 15 outages](ieee14_n1_pglib_results/contingency_ranking.csv)

## Explore the results

Download [ieee14_dashboard.html](ieee14_dashboard.html) and open it locally in a browser. Select an outage to inspect bus voltages and line loadings. The dashboard uses the original dispatch. The table below also shows the corrective runs for the 1–2 outage.

| Operating point | Loss (MW) | Peak loading | Voltage range (pu) | Buses above 1.05 pu |
|---|---:|---:|---:|---:|
| Intact network | 13.39 | 59.07% | 1.0100–1.0900 | 9 |
| Line 1–2 open | 41.97 | 206.03% | 0.9935–1.0900 | 6 |
| Redispatch | 6.05 | 58.70% | 1.0100–1.0900 | 9 |
| Redispatch with reactive limits | 6.05 | 58.70% | 1.0100–1.0900 | 9 |
| Add voltage control | 6.34 | 58.86% | 1.0050–1.0450 | 0 |

> **Bus 3 assumption.** In the original IEEE 14-bus system, bus 3 has a synchronous condenser. It cannot supply 50 MW of sustained active power. The corrective cases assume a dispatchable generator at bus 3. The base case and all 15 outage screenings keep its active output at 0 MW.

Generation rose from 40 to 140 MW at bus 2 and from 0 to 50 MW at bus 3. Setting buses 1, 6 and 8 to 1.04 pu then cleared the remaining overvoltages at an additional loss of 0.29 MW. Final losses were 84.91% below the uncorrected outage value.

## Why the two rankings differ

The [original study](ieee14_n1_results/contingency_ranking.csv) used placeholder line limits and ranked 9–14 first. The [rated study](ieee14_n1_pglib_results/contingency_ranking.csv) uses synthetic PGLib-OPF v23.07 Rate A limits for all 20 branches. These limits expose the overload on 1–5 and move the 1–2 outage to first place. The reports and dashboard use the rated study.

Each Newton–Raphson AC power flow starts from the intact network with one of 15 lines removed. All 15 cases converged with no unsupplied buses. The ranking therefore follows the severity score, which adds the total voltage excursion outside 0.95–1.05 pu divided by 0.05 to the total loading excess above 100% in percentage points divided by 100. The score includes pre-existing overvoltages.

## Reproduce the Python results

Run these commands from the repository root using Python 3.12. The versions in [requirements.txt](requirements.txt) were tested in a fresh environment. The scripts overwrite generated outputs, so use a working copy to preserve the original exports.

```bash
python -m pip install -r requirements.txt
python ieee14_n1_pglib_ratings.py
python ieee14_dashboard.py
python ieee14_n1_redispatch.py
python ieee14_n1_redispatch_q_after.py
python ieee14_voltage_control.py
```

Compare the three corrective summaries for [redispatch](ieee14_redispatch_results/comparison.csv), [reactive limits](ieee14_redispatch_q_limited_results/comparison.csv) and [voltage control](ieee14_voltage_control_results/comparison.csv).

## Cross-check in MATLAB

With MATPOWER 8.1 on the MATLAB path, open [Validation/Matlab](Validation/Matlab) and run the following scripts.

```matlab
IEEE14_N1_Validation
IEEE14_Severity_Validation
IEEE14_Corrective_Validation
```

The scripts write CSVs to the current MATLAB folder. Compare them with the [saved exports](Validation/Results) by outage endpoints or corrective scenario. Both tools agreed on all 15 ranks and identified the same most heavily loaded branch in each case. The largest absolute differences were 1.23 × 10⁻⁷ MW for losses and 3.15 × 10⁻⁷ percentage points for peak loading.

## Scope

This steady-state benchmark covers line outages only. Screening leaves generator reactive limits disabled. No reactive limit became binding after redispatch, so the corrective runs did not test PV-to-PQ switching. The proposed settings address one outage under synthetic ratings. Dynamic stability, ramp rates and dispatch costs remain outside the study.
