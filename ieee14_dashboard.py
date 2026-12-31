from pathlib import Path
import csv, json
root = Path(__file__).resolve().parent
folder = root / "ieee14_n1_pglib_results"
rank = list(csv.DictReader((folder / "contingency_ranking.csv").open(newline="", encoding="utf-8-sig")))
volt = list(csv.DictReader((folder / "bus_voltages_pu.csv").open(newline="", encoding="utf-8-sig")))
line = list(csv.DictReader((folder / "line_loading_percent.csv").open(newline="", encoding="utf-8-sig")))
data = json.dumps({"rank": rank, "volt": volt, "line": line}).replace("</", "<\\/")
page = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>IEEE 14 N-1 Explorer</title>
<style>body{font:15px/1.5 Segoe UI,sans-serif;background:#edf3f6;color:#163044;margin:0}header{background:#123246;color:white;padding:24px}
main{max-width:1100px;margin:auto;padding:20px}.warning{background:#fff0ca;padding:14px;border-left:4px solid #c88d12}
section{background:white;margin:14px 0;padding:18px;border-radius:10px}select{font:inherit;padding:8px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{text-align:left;padding:6px;border-bottom:1px solid #dce6eb}
.bad{color:#b12835;font-weight:bold}
</style></head><body><header><h1>IEEE 14-bus N-1 Explorer</h1>
<p>Interactive screening of 15 single-line outages</p></header><main>
<div class="warning"><b>Benchmark only.</b> PGLib Rate A limits are synthetic; this is not an operational security assessment.</div>
<section><p>Original dispatch; Q limits not enforced. Severity is heuristic.</p><label>Scenario <select id="scenario"></select></label><div id="summary"></div></section>
<section><h2>Bus voltage (pu)</h2><p>Outside 0.95-1.05 highlighted.</p><div id="buses"></div></section>
<section><h2>Line loading (% of Rate A)</h2><p>Outaged branch shown as OUT. Transformer loading is included in summary maxima.</p><div id="lines"></div></section>
</main><script>
const d=__DATA__, s=document.getElementById('scenario');
Object.keys(d.volt[0]).slice(1).forEach(k=>s.add(new Option(k,k)));
function view(a,k,ix,v){
let id=Object.keys(a[0])[0];
return '<table><tr><th>Index</th><th>Value</th><th>Relative bar</th></tr>'+a.map(x=>{
let z=x[k], n=+z, out=!v&&x[id]===ix;
if(!z||!Number.isFinite(n)) return `<tr><td>${x[id]}</td><td>n/a</td></tr>`;
let bad=v?(n<.95||n>1.05):n>100;
return `<tr><td>${x[id]}</td><td class="${bad?'bad':''}">${out?'OUT':n.toFixed(3)}</td><td>`+
(out?'':`<meter max="${v?1.1:220}" value="${n}"></meter>`)+`</td></tr>`;
}).join('')+'</table>';
}
const el=id=>document.getElementById(id);
function draw(){
let k=s.value, ix=(k.match(/^L(\d+)/)||[])[1], r=d.rank.find(x=>x.line_index===ix);
el('summary').innerHTML=r?`<p>Rank ${r.rank} | Severity ${(+r.severity).toFixed(3)} | Converged  ${r.converged} | Unsupplied ${r.unsupplied_count}</p>`+
`<p>Voltage violations ${r.voltage_violations} | Overloads ${r.overloads} | Max loading ${(+r.max_loading_percent).toFixed(2)}% | Loss ${(+r.loss_mw).toFixed(2)} MW</p>`:'<p>Base case</p>';
el('buses').innerHTML=view(d.volt,k,ix,true);
el('lines').innerHTML=view(d.line,k,ix,false);
}
s.onchange=draw; draw();
</script></body></html>
'''
(root / "ieee14_dashboard.html").write_text(page.replace("__DATA__", data), encoding="utf-8")
print("Dashboard:", root / "ieee14_dashboard.html")