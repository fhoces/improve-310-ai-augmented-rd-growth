import sys, runpy, io, contextlib, os
import statsmodels.formula.api as smf
here = os.path.dirname(os.path.abspath(__file__)); I = sys.argv[1]; import tempfile
sys.argv = ["run_all.py", I, tempfile.mkdtemp()]
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(os.path.join(here, "..", "code", "run_all.py"))
bad = 0
for nm, f in [("c1", "y~lS+lC+extra+reimp"), ("c2", "y~lS+lC+extra+reimp+trend")]:
    r = smf.ols(f, data=g["pool"]).fit(cov_type="HC0")
    for c in ["lS", "lC"]:
        d = abs(r.params[c] - g[nm]["b"][c]); bad += d > 1e-6; print(nm, c, round(r.params[c], 5), round(g[nm]["b"][c], 5))
    bad += abs(r.llf - g[nm]["ll"]) > 1e-6
print("PASSED" if not bad else "FAILED"); sys.exit(bool(bad))
