# IEEE 14-bus base case: all branches in service
import pandapower as pp
import pandapower.networks as pn

# Load the test network and solve its base-case power flow.
net = pn.case14()
pp.runpp(net, algorithm="nr", numba=False)

# Inspect the bus voltage magnitude and angle.
print("Converged:", net.converged)
print("\nBus voltage (p.u.) and angle (degrees):")
results = net.bus[["name"]].join(net.res_bus[["vm_pu", "va_degree"]])
print(results.round(4).to_string())
