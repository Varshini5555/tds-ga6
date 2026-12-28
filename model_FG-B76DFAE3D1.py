# TDS GA8 Formaliser's Gauntlet - instance FG-B76DFAE3D1
# Solver: ortools CP-SAT. Reconciled per prose brief (Section G waives F: J4 cleared for M4).
from ortools.sat.python import cp_model
INSTANCE = "FG-B76DFAE3D1"
lines = ["M1","M2","M3","M4","M5","M6"]
tier = {m:i+1 for i,m in enumerate(lines)}
cost = {
"J1":{"M1":8,"M2":12,"M3":12,"M4":1,"M5":11,"M6":13},"J2":{"M1":8,"M2":10,"M3":10,"M4":7,"M5":3,"M6":8},
"J3":{"M1":12,"M2":9,"M3":8,"M4":13,"M5":1,"M6":8},"J4":{"M1":10,"M2":8,"M3":9,"M4":1,"M5":12,"M6":7},
"J5":{"M1":9,"M2":9,"M3":9,"M4":10,"M5":11,"M6":2},"J6":{"M1":7,"M2":9,"M3":3,"M4":13,"M5":11,"M6":8},
"J7":{"M1":7,"M2":12,"M3":1,"M4":10,"M5":13,"M6":7},"J8":{"M1":13,"M2":11,"M3":8,"M4":1,"M5":13,"M6":10},
"J9":{"M1":13,"M2":2,"M3":7,"M4":12,"M5":13,"M6":7},"J10":{"M1":1,"M2":7,"M3":8,"M4":8,"M5":8,"M6":10},
"J11":{"M1":7,"M2":1,"M3":9,"M4":10,"M5":12,"M6":8},"J12":{"M1":8,"M2":7,"M3":11,"M4":12,"M5":7,"M6":1},
"J13":{"M1":8,"M2":13,"M3":2,"M4":11,"M5":13,"M6":9},"J14":{"M1":13,"M2":9,"M3":10,"M4":13,"M5":7,"M6":3},
"J15":{"M1":7,"M2":13,"M3":10,"M4":1,"M5":12,"M6":7},"J16":{"M1":11,"M2":11,"M3":9,"M4":7,"M5":1,"M6":10},
"J17":{"M1":2,"M2":12,"M3":12,"M4":1,"M5":7,"M6":13},"J18":{"M1":7,"M2":1,"M3":11,"M4":12,"M5":9,"M6":13},
}
elig = {
"J1":["M2","M4","M5"],"J2":["M2","M3","M4","M5"],"J3":["M3","M5"],"J4":["M1","M4","M6"],
"J5":["M2","M3","M5","M6"],"J6":["M3","M6"],"J7":["M3","M5"],"J8":["M1","M2","M4"],
"J9":["M2","M3","M4","M5"],"J10":["M1","M3"],"J11":["M2","M3","M4","M5"],"J12":["M4","M6"],
"J13":["M1","M3","M5"],"J14":["M1","M2","M6"],"J15":["M3","M4"],"J16":["M1","M5"],
"J17":["M1","M4"],"J18":["M2","M4","M5"],
}
jobs = list(cost)
sep = [("J13","J4"),("J10","J5"),("J17","J8"),("J5","J6"),("J10","J8")]
prec = [("J1","J5"),("J18","J6"),("J6","J12"),("J17","J1")]
m = cp_model.CpModel()
b = {(j,l): m.NewBoolVar(f"{j}_{l}") for j in jobs for l in elig[j]}
for j in jobs: m.Add(sum(b[(j,l)] for l in elig[j]) == 1)
for l in lines:
    load = [b[(j,l)] for j in jobs if l in elig[j]]
    m.Add(sum(load) <= 4)
    if l == "M1": m.Add(sum(load) == 2)
for a,c in sep:
    for l in lines:
        if l in elig[a] and l in elig[c]: m.Add(b[(a,l)] + b[(c,l)] <= 1)
t = {j: m.NewIntVar(1,6,f"t_{j}") for j in jobs}
for j in jobs: m.Add(t[j] == sum(tier[l]*b[(j,l)] for l in elig[j]))
for hi,lo in prec: m.Add(t[hi] < t[lo])
m.Minimize(sum(cost[j][l]*b[(j,l)] for j in jobs for l in elig[j]))
s = cp_model.CpSolver(); s.Solve(m)
print({j: next(l for l in elig[j] if s.Value(b[(j,l)])) for j in jobs}, s.ObjectiveValue())
