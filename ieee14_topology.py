from pathlib import Path
import pandapower.networks as pn
import networkx as nx
net = pn.case14()
g = nx.Graph()
g.add_nodes_from(net.bus.index)
lines = list(zip(net.line.from_bus, net.line.to_bus))
trafos = list(zip(net.trafo.hv_bus, net.trafo.lv_bus))
g.add_edges_from(lines + trafos)
p = nx.spring_layout(g, seed=14)
xy = {i:(400+300*v[0], 300+210*v[1]) for i,v in p.items()}
s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600">']
for es,c in [(lines,'steelblue'), (trafos,'darkorange')]:
    for a,b in es:
        s.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="3"/>' % (*xy[a],*xy[b],c))
for i,(x,y) in xy.items():
    s.append(f'<circle cx="{x}" cy="{y}" r="18" fill="#cce6ec"/>')
    s.append(f'<text x="{x}" y="{y+5}" text-anchor="middle">{net.bus.at[i,"name"]}</text>')
s.insert(1, '<rect width="800" height="600" fill="white"/>')
s.append('<text x="20" y="30">IEEE 14-bus | blue: line; orange: transformer | schematic</text>')
Path(__file__).with_name('ieee14_topology.svg').write_text(''.join(s) + '</svg>', encoding='utf-8')

