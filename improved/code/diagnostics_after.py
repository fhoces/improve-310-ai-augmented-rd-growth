"""Diagnostics chosen AFTER the miss was seen. They explain it and replace nothing. python3 code/diagnostics_after.py <inputs> [<out>]"""
import sys, os, io, contextlib, runpy
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__)); I = sys.argv[1]; O = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "out")
sys.argv = ["run_all.py", I, O]
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(os.path.join(here, "run_all.py"))
ols, G, BASE, pool, V = g["ols"], g["G"], g["BASE"], g["pool"], g["V"]; T2 = BASE + ["trend"]; out = []
sh = lambda r: r["b"]["lC"] / (r["b"]["lC"] + r["b"]["lS"])
def add(nm, k): a, b = ols(k, BASE), ols(k, T2); out.append([nm, len(k), sh(a), G(a), sh(b), G(b)])
add("main", pool)
for q in (1, 3, 5): add(f"without the {q} smallest gains", pool.drop(pool.y.nsmallest(q).index))
P = [V[m + "_beta"] / (V[m + "_beta"] + V[m + "_gamma"]) for m in ("C1", "C2")]
out.append(["paper, printed C1 and C2", int(V.n_pooled), P[0], V.C1_growth, P[1], V.C2_growth])
rng = np.random.default_rng(310); B = []
for _ in range(2000):
    k = pool.iloc[rng.integers(0, len(pool), len(pool))]; B.append([sh(ols(k, BASE)), sh(ols(k, T2))])
q = np.nanpercentile(np.array(B), [5, 95], axis=0)
out.append(["main, 90 percent interval of the share, low (bootstrap)", len(pool), q[0, 0], np.nan, q[0, 1], np.nan])
out.append(["main, 90 percent interval of the share, high (bootstrap)", len(pool), q[1, 0], np.nan, q[1, 1], np.nan])
pd.DataFrame(out, columns=["reading", "n", "C1_capital_share", "C1_growth", "C2_capital_share", "C2_growth"]).round(3).to_csv(os.path.join(O, "diagnostics_after.tsv"), sep="\t", index=False)
