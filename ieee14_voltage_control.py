# IEEE 14-bus N-1 line outage study
from pathlib import Path
import copy
import pandas as pd
import pandapower as pp
import pandapower.networks as pn
import pandapower.topology as topo

# PGLib-OPF v23.07 case14_ieee Rate A (MVA); synthetic benchmark limits.
RATES = {(1,2):472, (1,5):128, (2,3):145, (2,4):158, (2,5):161, (3,4):160, (4,5):664, (4,7):141, (4,9):53, (5,6):117, (6,11):134, (6,12):104, (6,13):201, (7,8):167, (7,9):267, (9,10):325, (9,14):99, (10,11):141, (12,13):99, (13,14):76}
def branch_loading(net, kind):
    elems = getattr(net, kind)
    res = getattr(net, "res_" + kind)
    a, b, p, q = ("from_bus", "to_bus", "from", "to") if kind == "line" else ("hv_bus", "lv_bus", "hv", "lv")
    rates = pd.Series([RATES[tuple(sorted((int(row[a])+1, int(row[b])+1)))] for _, row in elems.iterrows()], index=elems.index)
    s1 = (res["p_" + p + "_mw"]**2 + res["q_" + p + "_mvar"]**2)**0.5
    s2 = (res["p_" + q + "_mw"]**2 + res["q_" + q + "_mvar"]**2)**0.5
    return 100 * pd.concat([s1, s2], axis=1).max(axis=1, skipna=False) / rates
# Illustrative L0 redispatch with enforce_q_lims=True; post-check all P/Q bounds.
OUT = Path(__file__).resolve().parent / "ieee14_voltage_control_results"
OUT.mkdir(exist_ok=True)
base = pn.case14()
l0 = base.line.index[(base.line.from_bus == 0) & (base.line.to_bus == 1)].item()
l1 = base.line.index[(base.line.from_bus == 0) & (base.line.to_bus == 4)].item()
g2 = base.gen.index[base.gen.bus == 1].item()
g3 = base.gen.index[base.gen.bus == 2].item()
p2, p3 = base.gen.at[g2, "p_mw"] + 100.0, base.gen.at[g3, "p_mw"] + 50.0
assert base.gen.at[g2, "min_p_mw"] <= p2 <= base.gen.at[g2, "max_p_mw"]
assert base.gen.at[g3, "min_p_mw"] <= p3 <= base.gen.at[g3, "max_p_mw"]
rows = []
voltages, line_loads = {}, {}
for case in ("after",):
    n = copy.deepcopy(base)
    n.line.at[l0, "in_service"] = False
    if case == "after": n.gen.at[g2, "p_mw"], n.gen.at[g3, "p_mw"] = p2, p3
    n.ext_grid.loc[n.ext_grid.bus == 0, "vm_pu"] = 1.04
    n.gen.loc[n.gen.bus.isin([5, 7]), "vm_pu"] = 1.04
    
    pp.runpp(n, algorithm="nr", numba=False, enforce_q_lims=True, max_iteration=100)
    assert n.converged and n.res_bus.vm_pu.notna().all()
    l, t = branch_loading(n, "line"), branch_loading(n, "trafo")
    loads = pd.concat([l, t])
    v = n.res_bus.vm_pu
    line_loads[case], voltages[case] = l, v.rename(index=lambda x: x + 1)
    cols = ["bus", "min_p_mw", "max_p_mw", "min_q_mvar", "max_q_mvar"]
    g = n.gen.reindex(columns=cols).join(n.res_gen[["p_mw", "q_mvar"]])
    e = n.ext_grid.reindex(columns=cols).join(n.res_ext_grid[["p_mw", "q_mvar"]])
    g["type"], e["type"] = "gen", "slack"
    bounds = pd.concat([e, g], ignore_index=True)
    bounds["bus"] += 1
    bounds["p_ok"] = bounds.p_mw.ge(bounds.min_p_mw - 1e-6) & bounds.p_mw.le(bounds.max_p_mw + 1e-6)
    bounds["q_ok"] = bounds.q_mvar.ge(bounds.min_q_mvar - 1e-6) & bounds.q_mvar.le(bounds.max_q_mvar + 1e-6)
    bounds.to_csv(OUT / f"generators_{case}.csv", index=False)
    r = {"scenario": case, "line_1_5_pct": l.at[l1], "max_branch_pct": loads.max()}
    r.update({"overloads": int(loads.gt(100).sum()), "v_min_pu": v.min(), "v_max_pu": v.max()})
    r["voltage_violations"] = int((v.lt(0.95) | v.gt(1.05)).sum())
    r["slack_p_mw"], r["slack_q_mvar"] = n.res_ext_grid.p_mw.sum(), n.res_ext_grid.q_mvar.sum()
    r["p_failed_or_unknown"], r["q_failed_or_unknown"] = int((~bounds.p_ok).sum()), int((~bounds.q_ok).sum())
    r["loss_mw"] = n.res_line.pl_mw.sum() + n.res_trafo.pl_mw.sum()
    rows.append(r)
    tr = n.trafo[["hv_bus", "lv_bus"]] + 1
    tr["rateA_percent"] = t
    tr.to_csv(OUT / f"transformers_{case}.csv", index_label="trafo_index")
summary = pd.DataFrame(rows)
summary.to_csv(OUT / "comparison.csv", index=False)
pd.DataFrame(voltages).to_csv(OUT / "voltages.csv", index_label="bus")
lines = base.line[["from_bus", "to_bus"]] + 1
lines.join(pd.DataFrame(line_loads)).to_csv(OUT / "line_comparison.csv", index_label="line_index")
print("1-2 outage, redispatch:", p2, p3, "MW; V targets at 1, 6, 8: 1.04 pu")
print("Generator Q limits enforced; P/Q bounds including slack post-checked; failed includes missing bounds.")
print(summary.to_string(index=False))
print("Results saved to", OUT)
