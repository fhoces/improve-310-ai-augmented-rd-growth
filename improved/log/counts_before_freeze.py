# Sample sizes ONLY (no regression) under the readings of the baseline that the paper's words allow. Run before the freeze.
import pandas as pd,numpy as np,re,sys
I=sys.argv[1]
key=lambda u: (re.search(r"(\d{4}\.\d{4,5})",str(u)) or [None,str(u)])[1]
for n in ["imagenet","ms_coco"]:
    b=pd.read_csv(f"{I}/{n}_baseline_data.csv"); b["d"]=pd.to_datetime(b.Date,errors="coerce",format="mixed",dayfirst=True)
    v=[c for c in b if c.endswith("top-1-error")]
    for c in v+["Avg"]: b[c]=pd.to_numeric(b[c],errors="coerce")
    d=pd.read_csv(f"{I}/{n}_data.csv"); d["d"]=pd.to_datetime(d.pub_date)
    P=1-d.top_1_error/100 if n=="imagenet" else d["BOX.AP"]/100
    f=(lambda x:1-x/100) if n=="imagenet" else (lambda x:x/100)
    L=b.melt(id_vars=["d"],value_vars=v,value_name="p").dropna(subset=["p","d"])
    A=b.dropna(subset=["Avg","d"])
    own=b.assign(k=b["Publication URL"].map(key)).groupby("k").Avg.median()
    R={}
    R["own publication's median (Avg)"]=d.url.map(key).map(own)
    R["year, all baseline values"]=d.year.map(L.groupby(L.d.dt.year).p.median())
    R["year, median of Avg"]=d.year.map(A.groupby(A.d.dt.year).Avg.median())
    R["previous year, all values"]=(d.year-1).map(L.groupby(L.d.dt.year).p.median())
    R["12 months up to the date, all values"]=d.d.map(lambda t:L.p[(L.d<=t)&(L.d>t-pd.DateOffset(months=12))].median())
    S=d.human_capital>0
    print(n,"rows",len(d))
    for k,x in R.items():
        B=f(x); g=np.log(P/B)+np.log((1-B)/(1-P))
        print(f"  {k:40s} baseline present {x.notna().sum():4d}  gain>0 {(g>0).sum():4d}  and human capital>0 {((g>0)&S).sum():4d}")
