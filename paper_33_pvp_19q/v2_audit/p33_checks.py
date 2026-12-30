import json, sys
import numpy as np
from pathlib import Path
import p33_exact as E
R = Path(__file__).resolve().parent.parent / "results"
for f in ("obs22_pentachoric_ibm_heron_20260425T085239.json", "obs22_pentachoric_ibm_eagle_20260425T085252.json"):
    d = json.loads((R / f).read_text()); M = np.array(d["measurement"]["R_matrix"])
    c = np.array([M[i] for i in E.CYC]); o = np.array([M[i] for i in E.ANTI + E.DIAG])
    gap = c.mean() - o.mean(); sem = np.sqrt(c.std(ddof=1) ** 2 / 3 + o.std(ddof=1) ** 2 / 6)
    N = d["parameters"]["n_trials"] * d["parameters"]["shots"]
    se = lambda x: np.sqrt(((1 + x * x) / 2) * (1 - (1 + x * x) / 2) / N) / x
    shot = np.sqrt(sum(se(x) ** 2 for x in c) / 9 + sum(se(x) ** 2 for x in o) / 36)
    a = np.mean([M[i] for i in E.ANTI])
    print(f"{d['backend']}: gap {gap:.4f}; file sigma {d['measurement']['R_sigma']:.2f}; cell-spread sem {sem:.4f} -> {gap/sem:.2f}; "
          f"shot-noise se {shot:.4f} -> {gap/shot:.1f}; cycled-anti {c.mean()-a:+.4f}; argmax {[E.LAB[int(i)][0] for i in M.argmax(1)]}; file verdict: {d['verdict'][:40]}")
d = json.loads((R / "obs22_pentachoric_ibm_v2_ideal_20260425T150248.json").read_text())
print("ideal file keys:", list(d.keys())); m = d.get("measurement", d)
print({k: (v if not isinstance(v, (list, dict)) else "...") for k, v in m.items()} if isinstance(m, dict) else m)
for mode in ("rand_internal", "rand_all"):
    g = [E.stats(E.matrix(1, 0.5, mode=mode, seed=100 + s))[3] for s in range(20)]
    print(mode, "random circuits with paper-gap >= 0.1618:", sum(x >= 0.1618 for x in g), "of 20; |gap| >= 0.1618:", sum(abs(x) >= 0.1618 for x in g))
# does the read-out depend on the labels at A and B?
for labs in (["alpha", "alpha", "alpha"], ["beta", "gamma", "alpha"], ["gamma", "beta", "alpha"]):
    print(labs, np.round(E.overlaps(E.final_state(labs, 1, 0.5), (14, 15))[0], 4))
