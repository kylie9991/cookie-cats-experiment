from pathlib import Path
from urllib.request import urlretrieve
import hashlib
import pandas as pd
import numpy as np

root = Path(__file__).resolve().parent
raw = root / 'cats.csv'
if not raw.exists():
    urlretrieve('https://raw.githubusercontent.com/nsy0079/cookie-cats-ab-test/main/data/cookie_cats.csv',raw)
if hashlib.sha256(raw.read_bytes()).hexdigest() != '91bb91e2e25f42f6bd6d4920346d8f89ecb82fe442b257272cc258dbcc8e9c97':
    raise ValueError('Source changed. Review before running.')
from math import erfc,sqrt
df=pd.read_csv(raw)
assert len(df)==90189 and df.userid.is_unique and not df.isna().any().any()
assert set(df.version)=={'gate_30','gate_40'}
assert (df.sum_gamerounds>=0).all()
A,B=[g for _,g in df.groupby('version',sort=True)]
rng=np.random.default_rng(2026)
# Hypothetical 50/50 allocation. Confirm the target allocation before interpreting this diagnostic.
srm=erfc(abs(len(A)-len(B))/sqrt(2*len(df)))
print('equal allocation p:',srm)
out=[]
for day in [1,7]:
    col=f'retention_{day}'
    assert set(df[col])=={True,False}
    a,b=A[col].mean(),B[col].mean()
    pooled=df[col].mean()
    se=sqrt(pooled*(1-pooled)*(1/len(A)+1/len(B)))
    p=erfc(abs(b-a)/(se*sqrt(2)))
    # Resampling a binary mean is exactly equivalent to drawing binomial counts.
    def draw(g):
        return rng.binomial(len(g),g[col].mean(),50000)/len(g)
    lo,hi=np.quantile(draw(B)-draw(A),[.025,.975])
    assert lo < b-a < hi
    out.append([day,len(A),len(B),A[col].sum(),B[col].sum(),100*a,100*b,100*(b-a),100*lo,100*hi,p,min(1,2*p)])
stats=pd.DataFrame(out,columns='day n30 n40 back30 back40 rate30 rate40 diff_pp low_pp high_pp p bonferroni'.split())
stats.to_csv(root/'retention.csv',index=False,float_format='%.6f')
print(stats.to_string(index=False))
# Retain all players in the primary analysis. Explore heavy tails separately.
cap=df.sum_gamerounds.quantile(.99)
rounds=df.assign(capped=df.sum_gamerounds.clip(upper=cap)).groupby('version').agg(
    mean=('sum_gamerounds','mean'),median=('sum_gamerounds','median'),
    maximum=('sum_gamerounds','max'),capped_mean=('capped','mean'))
rounds.to_csv(root/'rounds.csv')
print(rounds)
