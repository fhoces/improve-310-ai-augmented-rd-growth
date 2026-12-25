"""Study 310: pooled computer vision estimate and the growth number. python3 code/run_all.py <inputs folder> [<out folder>]"""
import os, sys
import numpy as np, pandas as pd

NEED = ["imagenet_data.csv", "ms_coco_data.csv", "imagenet_baseline_data.csv", "ms_coco_baseline_data.csv", "paper_values.tsv"]
if len(sys.argv) < 2: sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
I = sys.argv[1]
O = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
for f in NEED:
    if not os.path.exists(os.path.join(I, f)): sys.exit("STOP: input missing: " + f)
os.makedirs(O, exist_ok=True)
rd = lambda f, **k: pd.read_csv(os.path.join(I, f), **k)
V = rd("paper_values.tsv", sep="\t").set_index("item").value.astype(float)

def baseline_cells(f):
    b = rd(f)
    b["d"] = pd.to_datetime(b.Date, errors="coerce", format="mixed", dayfirst=True)
    cells = [c for c in b.columns if c.startswith("Baseline") and c.endswith("top-1-error")]
    for c in cells + ["Avg"]: b[c] = pd.to_numeric(b[c], errors="coerce")
    b["key"] = b["Publication URL"].astype(str).str.extract(r"(\d{4}\.\d{4,5})")[0].fillna(b["Publication URL"].astype(str))
    long = b.melt(id_vars=["d"], value_vars=cells, value_name="v").dropna(subset=["d", "v"])
    return b, long

def load(task):
    image = task == "image"
    m = rd("imagenet_data.csv" if image else "ms_coco_data.csv")
    b, L = baseline_cells("imagenet_baseline_data.csv" if image else "ms_coco_baseline_data.csv")
    d = pd.DataFrame({"P": 1 - m.top_1_error / 100 if image else m["BOX.AP"] / 100, "S": m.human_capital, "C": m.final_compute_estimate,
        "extra": (m.extra_data > 0).astype(int), "extra_file": m.extra_data, "reimp": m.reimplementation, "year": m.year, "months": m.num_date, "mark": m.to_be_included if image else m.Included})
    d["object"] = 0 if image else 1
    y, when = L.d.dt.year, pd.to_datetime(m.pub_date)
    a = b.dropna(subset=["d", "Avg"])
    key = m.url.astype(str).str.extract(r"(\d{4}\.\d{4,5})")[0].fillna(m.url.astype(str))
    v = {"year": m.year.map(L.groupby(y).v.median()),
         "own": key.map(b.groupby("key").Avg.median()),
         "year_avg": m.year.map(a.groupby(a.d.dt.year).Avg.median()),
         "previous_year": (m.year - 1).map(L.groupby(y).v.median()),
         "rolling": when.map(lambda t: L.v[(L.d <= t) & (L.d > t - pd.DateOffset(months=12))].median())}
    for k, x in v.items():
        d["B_" + k] = 1 - x / 100 if image else x / 100
        d["Bwrong_" + k] = x / 100
    return d

def sample(d, base="B_year"):
    B = d[base]; g = np.log(d.P / B) + np.log((1 - B) / (1 - d.P))
    d = d.assign(g=g)
    why = np.where(d.mark != 1, "not marked for inclusion", np.where(~d.g.notna(), "no baseline", np.where(d.g <= 0, "gain not positive", np.where(d.S <= 0, "human capital zero", "kept"))))
    d = d.assign(why=why); k = d[d.why == "kept"].copy()
    k["y"], k["lS"], k["lC"], k["trend"] = np.log(k.g), np.log(k.S), np.log(k.C), k.year - 2012
    return d, k

def ols(k, cols, year_effects=False):
    X = pd.DataFrame({"const": 1.0}, index=k.index)
    for c in cols: X[c] = k[c].astype(float)
    if year_effects: X = pd.concat([X, pd.get_dummies(k.year, prefix="y", drop_first=True).astype(float)], axis=1)
    X = X.loc[:, [c for c in X if c == "const" or X[c].nunique() > 1]]
    A, y = X.values, k.y.values; n, p = A.shape
    XI = np.linalg.pinv(A.T @ A); b = XI @ A.T @ y; e = y - A @ b
    se = np.sqrt(np.diag(XI @ (A.T * e**2) @ A @ XI) * (n - 1) / (n - p))
    ll = -n / 2 * (np.log(2 * np.pi * (e @ e) / n) + 1)
    e2 = e**2; h = A @ (XI @ A.T @ e2); lm = n * (1 - ((e2 - h) ** 2).sum() / ((e2 - e2.mean()) ** 2).sum())
    from scipy.stats import chi2
    return dict(b=dict(zip(X.columns, b)), se=dict(zip(X.columns, se)), n=n, ll=ll, bp=chi2.sf(lm, p - 1))

def growth(beta, gamma, n):
    f = beta / (beta + gamma); g0, th = V.gamma_calibrated, V.theta; b1 = f / (1 - f) * g0
    return (b1 + g0) / (1 - b1 - th) * n if b1 + th < 1 else np.nan

# population growth from the printed pairs of the other four models only
lo, hi = 0.0, 99.0
for m in ["A1", "A2", "B1", "B2"]:
    u = growth(V[m + "_beta"], V[m + "_gamma"], 1.0); lo, hi = max(lo, (V[m + "_growth"] - .05) / u), min(hi, (V[m + "_growth"] + .05) / u)
if lo > hi: sys.exit("STOP: no population growth fits the four printed pairs")
one = [x / 10 for x in range(1, 100) if lo <= x / 10 <= hi]
npop = one[0] if len(one) == 1 else (lo + hi) / 2

BASE = ["lS", "lC", "extra", "reimp"]
def pair(img, obj, base="B_year", extra=(), months=False, ye=False):
    """Pooled C1 and C2."""
    k = pd.concat([sample(img, base)[1], sample(obj, base)[1]], ignore_index=True)
    if months: k["trend"] = k.months / 12
    return k, ols(k, BASE + list(extra)), ols(k, BASE + list(extra) + ([] if ye else ["trend"]), ye)
G = lambda r: growth(r["b"]["lC"], r["b"]["lS"], npop)

img, obj = load("image"), load("object")
di, ki = sample(img); do, ko = sample(obj)
pool, c1, c2 = pair(img, obj)
M = {"A1": ols(ki, BASE), "A2": ols(ki, BASE + ["trend"]), "B1": ols(ko, BASE), "B2": ols(ko, BASE + ["trend"]), "C1": c1, "C2": c2}
rows = []
for m, r in M.items():
    for nm, c in [("beta", "lC"), ("gamma", "lS"), ("trend", "trend")]:
        if c in r["b"] and m + "_" + nm in V: rows.append([m, nm, r["b"][c], r["se"][c], V[m + "_" + nm], r["n"], r["ll"], r["bp"]])
    rows.append([m, "growth", G(r), np.nan, V[m + "_growth"], r["n"], r["ll"], r["bp"]])
E = pd.DataFrame(rows, columns=["model", "item", "ours", "se", "paper", "n", "log_likelihood", "breusch_pagan_p"])
E.round(4).to_csv(os.path.join(O, "estimates.tsv"), sep="\t", index=False)
S = pd.concat([di.why.value_counts().rename("image"), do.why.value_counts().rename("object")], axis=1).fillna(0).astype(int)
S.to_csv(os.path.join(O, "sample.tsv"), sep="\t", index_label="rows")

ok = lambda x, t: bool(np.isfinite(x) and round(x + 1e-9, 1) == t)
hit = lambda a, b: ok(a, V.C1_growth) and ok(b, V.C2_growth)
g1, g2 = G(c1), G(c2); T = []
def chk(kind, name, a, b, passed): T.append(f"{'PASSED' if passed else 'FAILED'}\t{kind}\t{name}\tours {a}\tpaper {b}")
chk("MAIN", "growth C1 and C2, percent a year", f"{g1:.3f} and {g2:.3f}", f"{V.C1_growth} and {V.C2_growth}", hit(g1, g2))
chk("second", "times the 1948 to 2021 average", f"{g1/V.average_growth_1948_2021:.2f} and {g2/V.average_growth_1948_2021:.2f}", f"{V.fold_low} and {V.fold_high:.0f}",
    round(g1 / V.average_growth_1948_2021, 1) == V.fold_low and round(g2 / V.average_growth_1948_2021) == V.fold_high)
for nm, a, b in [("image", len(ki), V.n_image), ("object", len(ko), V.n_object), ("pooled", len(pool), V.n_pooled)]: chk("second", "sample " + nm, a, int(b), a == b)
for r in E[E.item != "growth"].itertuples(): chk("second", f"{r.model} {r.item} (se {r.se:.3f})", f"{r.ours:.3f}", r.paper, abs(r.ours / r.paper - 1) <= .04)
for m in ["A1", "A2", "B1", "B2"]: chk("second", m + " growth", f"{G(M[m]):.2f}", V[m + "_growth"], ok(G(M[m]), V[m + "_growth"]))
p1, p2 = [growth(V[m + "_beta"], V[m + "_gamma"], npop) for m in ("C1", "C2")]
chk("formula", f"growth from the printed C1, C2 at n = {npop:.3g} (n interval {lo:.3f} to {hi:.3f})", f"{p1:.3f} and {p2:.3f}", f"{V.C1_growth} and {V.C2_growth}", hit(p1, p2))
# tests that must miss the target
def must(name, a, b): chk("must miss", name, f"{a:.2f} and {b:.2f}", f"{V.C1_growth} and {V.C2_growth}", not hit(a, b))
must("capital share of today", V.today_growth_low, V.today_growth_high)
must("beta and gamma exchanged", growth(c1["b"]["lS"], c1["b"]["lC"], npop), growth(c2["b"]["lS"], c2["b"]["lC"], npop))
rng = np.random.default_rng(310); draws = []
for _ in range(200):
    q = pool.copy(); q["lC"] = rng.permutation(q.lC.values); draws.append([G(ols(q, BASE)), G(ols(q, BASE + ["trend"]))])
must("compute shuffled (median of 200)", *np.nanmedian(np.array(draws), axis=0))
_, w1, w2 = pair(img.assign(B_year=img.Bwrong_year), obj); must("image baseline errors read as accuracies", G(w1), G(w2))
open(os.path.join(O, "checks.txt"), "w").write("\n".join(T) + "\n")

# diagnostics, cannot replace the main result
D = []
def dg(name, t): D.append([name, t[1]["n"], *[round(x, 4) for x in (t[1]["b"]["lC"], t[1]["b"]["lS"], G(t[1]), t[2]["b"]["lC"], t[2]["b"]["lS"], G(t[2]))]])
dg("main", (pool, c1, c2))
for b in ["own", "year_avg", "previous_year", "rolling"]: dg("baseline: " + b, pair(img, obj, "B_" + b))
dg("extra data of objects 0.5 as in the file (main version until the second check)", pair(img, obj.assign(extra=obj.extra_file)))
dg("task dummy", pair(img, obj, extra=["object"]))
dg("trend in months / 12", pair(img, obj, months=True))
dg("year effects instead of the trend", pair(img, obj, ye=True))
pd.DataFrame(D, columns=["reading", "n", "C1_beta", "C1_gamma", "C1_growth", "C2_beta", "C2_gamma", "C2_growth"]).to_csv(os.path.join(O, "diagnostics.tsv"), sep="\t", index=False)
print("\n".join(T)); print("done")
