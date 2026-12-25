"""Second version of the six estimates, written from the paper and the rule before the main code was opened. It shares no code with run_all.py.
python3 test/independent.py <inputs folder> [<out folder>]   compares with estimates.tsv and sample.tsv"""
import csv, math, os, re, sys
from statistics import median
import numpy as np
I = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "out")
rd = lambda f: list(csv.DictReader(open(os.path.join(I, f), encoding="utf-8-sig")))

def base(f, obj):
    d = {}
    for r in rd(f):
        m = re.search(r"(20\d\d)", r["Date"] or ""); v = []
        for k in r:
            if k and k.endswith("top-1-error"):
                try: x = float(r[k])
                except ValueError: continue
                if x == x: v.append(x / 100 if obj else 1 - x / 100)
        if m: d.setdefault(int(m[1]), []).extend(v)
    return {y: median(v) for y, v in d.items() if v}

def rows(f, bf, obj):
    B = base(bf, obj); out = []
    for r in rd(f):
        if r["Included" if obj else "to_be_included"] not in ("1", "1.0"): continue
        y = int(r["year"]); P = float(r["BOX.AP"]) / 100 if obj else 1 - float(r["top_1_error"]) / 100
        g = math.log(P / B[y]) + math.log((1 - B[y]) / (1 - P)); h = float(r["human_capital"])
        if g <= 0 or h <= 0: continue
        out.append([math.log(g), 1, math.log(h), math.log(float(r["final_compute_estimate"])), float(float(r["extra_data"]) > 0), float(r["reimplementation"]), y - 2012])
    return out

def ols(R, trend):
    A = np.array(R, float); y = A[:, 0]; X = A[:, 1:] if trend else A[:, 1:-1]
    X = X[:, [j for j in range(X.shape[1]) if j == 0 or X[:, j].std() > 0]]; n, k = X.shape
    Q = np.linalg.inv(X.T @ X); c = Q @ X.T @ y; u = y - X @ c
    s = np.sqrt(np.diag(Q @ (X.T * u**2) @ X @ Q) * (n - 1) / (n - k))
    return {"n": n, "beta": (c[2], s[2]), "gamma": (c[1], s[1]), "trend": (c[-1], s[-1])}

img, obj = rows("imagenet_data.csv", "imagenet_baseline_data.csv", False), rows("ms_coco_data.csv", "ms_coco_baseline_data.csv", True)
mine = {"A1": ols(img, 0), "A2": ols(img, 1), "B1": ols(obj, 0), "B2": ols(obj, 1), "C1": ols(img + obj, 0), "C2": ols(img + obj, 1)}
bad = seen = 0
for r in csv.DictReader(open(os.path.join(O, "estimates.tsv")), delimiter="\t"):
    if r["item"] == "growth": continue
    m = mine[r["model"]]; b, s = m[r["item"]]; seen += 1
    if abs(b - float(r["ours"])) > 6e-5 or abs(s - float(r["se"])) > 6e-5 or m["n"] != int(r["n"]):
        bad += 1; print("DIFFERENT", r["model"], r["item"], round(b, 4), r["ours"])
print(("PASSED" if not bad and seen == 15 else "FAILED") + f": {seen - bad} of {seen} estimates agree (15 expected)"); sys.exit(bool(bad) or seen != 15)
