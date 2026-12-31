# IEEE 14-bus N-1 line outage study
from pathlib import Path
import copy
import pandas as pd
import pandapower as pp
import pandapower.networks as pn
import pandapower.topology as topo

OUT = Path(__file__).resolve().parent / "ieee14_n1_results"
OUT.mkdir(exist_ok=True)
VMIN, VMAX, LOAD_MAX = 0.95, 1.05, 100.0
base = pn.case14()
pp.runpp(base, algorithm="nr", numba=False)
base.res_bus.to_csv(OUT / "base_bus.csv")
base.res_line.to_csv(OUT / "base_line.csv")
base.res_trafo.to_csv(OUT / "base_transformer.csv")

cases = []
voltages = {"base": base.res_bus.vm_pu.copy()}
line_loads = {"base": base.res_line.loading_percent.copy()}
for i, line in base.line[base.line.in_service].iterrows():
    net = copy.deepcopy(base)
    net.line.at[i, "in_service"] = False
    isolated = sorted(topo.unsupplied_buses(net))
    case = {"line_index": int(i), "from_bus": int(line.from_bus) + 1, "to_bus": int(line.to_bus) + 1}
    case["unsupplied_buses"] = ",".join(str(b + 1) for b in isolated)
    case["unsupplied_count"] = len(isolated)
    try:
        pp.runpp(net, algorithm="nr", numba=False, check_connectivity=True)
        v = net.res_bus.vm_pu.copy()
        l = net.res_line.loading_percent.copy()
        t = net.res_trafo.loading_percent.copy()
        loading = pd.concat([l, t])
        case["converged"] = True
        case["v_min_pu"] = v.min()
        case["v_max_pu"] = v.max()
        case["voltage_violations"] = int(((v < VMIN) | (v > VMAX)).sum())
        case["max_loading_percent"] = loading.max()
        case["overloads"] = int((loading > LOAD_MAX).sum())
        case["loss_mw"] = net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum()
        v_excess = (VMIN - v).clip(lower=0).sum() + (v - VMAX).clip(lower=0).sum()
        load_excess = (loading - LOAD_MAX).clip(lower=0).sum()
        case["severity"] = v_excess / 0.05 + load_excess / 100
        label = f"L{i}: {case['from_bus']}-{case['to_bus']}"
        voltages[label] = v
        line_loads[label] = l
    except pp.LoadflowNotConverged:
        case["converged"] = False
        case["severity"] = float("nan")
        label = f"L{i}: {case['from_bus']}-{case['to_bus']}"
        voltages[label] = pd.Series(float("nan"), index=base.bus.index)
        line_loads[label] = pd.Series(float("nan"), index=base.line.index)
    case["unsupplied_load_mw"] = float(base.load.loc[base.load.bus.isin(isolated) & base.load.in_service, "p_mw"].sum())
    cases.append(case)
ranking = pd.DataFrame(cases).sort_values(["unsupplied_count", "converged", "severity"], ascending=[False, True, False])
ranking.insert(0, "rank", range(1, len(ranking) + 1))
ranking.to_csv(OUT / "contingency_ranking.csv", index=False)
pd.DataFrame(voltages).rename(index=lambda x: x + 1).to_csv(OUT / "bus_voltages_pu.csv", index_label="bus")
pd.DataFrame(line_loads).to_csv(OUT / "line_loading_percent.csv", index_label="line_index")
from html import escape
vm = pd.DataFrame(voltages).T
html = ['<!doctype html><meta charset="utf-8"><title>Voltage heatmap</title>']
html.append("<style>body{font-family:Arial;margin:2em}")
html.append("table{border-collapse:collapse}th,td{border:1px solid #bbb;")
html.append("padding:4px;text-align:center}</style>")
html.append("<h1>IEEE 14-bus voltage screening</h1>")
html.append("<p>Red: outside limits; yellow: near limits; green: normal; gray: missing. Values in pu.</p>")
html.append("<table><tr><th>Outage</th>" + "".join(f"<th>Bus {int(b)+1}</th>" for b in vm.columns) + "</tr>")
for label, row in vm.iterrows():
    html.append("<tr><th>" + escape(str(label)) + "</th>")
    for value in row:
        color = "#ddd" if pd.isna(value) else ("#f28b82" if value < VMIN or value > VMAX else ("#ffe082" if value < 0.97 or value > 1.03 else "#a5d6a7"))
        display = "N/A" if pd.isna(value) else f"{value:.3f}"
        html.append(f'<td style="background:{color}">{display}</td>')
    html.append("</tr>")
html.append("</table>")
(OUT / "voltage_heatmap.html").write_text("".join(html), encoding="utf-8")
print(ranking.to_string(index=False))
print("Results saved to", OUT)
