"""Exact relaxation for unique protected witness pairs with stateful receipts.
Per-pair projected role costs, global enumeration, attained full policy only.
"""
import itertools as it
from functools import lru_cache
import numpy as np
from witness_bound import classes,partition
INF=10**30
BAD=10**16
MODES=('adaptive','early','lab_independent')

def pair_cost(m,a,b,act):
    @lru_cache(None)
    def dp(t,g):
        if t==m.T:return 0
        if m.status(t,g[0],act)!=m.status(t,g[1],act):return INF
        z=m.meta[t][a][0];best=INF
        for name in m.catalog[z]:
            tr=m.step(t,g,name,act)
            if tr is None:continue
            cost,ns=tr
            if cost<best:best=min(best,cost+dp(t+1,ns))
        return best
    v=dp(0,((a,0,0,0,3),(b,0,0,0,3)));dp.cache_clear();return v

def solve_receipts(m,Search,stats=None):
    cls=classes(m)
    if cls is None or len(m.K)>24:return None
    tables=[]
    for a,b in cls:
        keys=set()
        for i in (a,b):
            for row in m.meta:
                x=row[i];keys.add(x[5]);keys.update(k for vals in x[8].values() for k,_,_ in vals)
        keys=sorted(keys)
        if len(keys)>14:return None
        costs=[]
        for v in range(1<<len(keys)):
            act=[0]*len(m.K)
            for j,k in enumerate(keys):act[k]=(v>>j)&1
            costs.append(min(BAD,pair_cost(m,a,b,tuple(act))))
        tables.append((keys,np.array(costs,dtype=np.int64)))
    # Global minimization over every shared role assignment. Each projection
    # is a lower bound allowing a pair's public trajectory to be known early.
    best=BAD;winners=[]
    for start in range(0,1<<len(m.K),1<<17):
        bits=np.arange(start,min(start+(1<<17),1<<len(m.K)),dtype=np.int64)
        totals=np.zeros(len(bits),dtype=np.int64)
        for keys,costs in tables:
            proj=np.zeros(len(bits),dtype=np.int64)
            for j,k in enumerate(keys):proj|=((bits>>k)&1)<<j
            totals=np.minimum(BAD,totals+costs[proj])
        low=int(totals.min())
        if low<best:best=low;winners=[]
        if low==best and low<BAD and len(winners)<128:winners.extend(int(x) for x in bits[totals==low][:128-len(winners)])
    if not winners:return None
    pairs=[];west=[];byz={z:[] for z in m.catalog}
    for a,b in cls:
        for row in m.meta:
            x,y=row[a],row[b];p=(x[1],y[1]);pairs.append(p);byz[x[0]].append(p);west.append((x[2],y[2]))
    f=partition(len(m.A),pairs,2);c=partition(len(m.B),west,2);found={}
    # These are only witness candidates, not restrictions on the optimum.
    # If the attained relaxation cannot be found, fall back to general exact search.
    for v in winners:
        act=tuple((v>>j)&1 for j in range(len(m.K)))
        for fm,cm in it.product((f,(0,)*len(f)),(c,(0,)*len(c))):
            for bits in it.product((0,1),repeat=len(byz)-1):
                qz=dict(zip(byz,(0,)+bits));rs=[]
                for q in (0,1):
                    r=[0]*len(fm)
                    for bit in (0,1):
                        ids=[i for i,x in enumerate(fm) if x==bit];idx={i:k for k,i in enumerate(ids)}
                        pp=[(idx[a],idx[b]) for z,ps in byz.items() if qz[z]==q for a,b in ps if a in idx and b in idx]
                        vals=partition(len(ids),pp,4)
                        for i,n in zip(ids,vals):r[i]=n
                    rs.append(tuple(r))
                cfg=(fm,cm,rs[0],rs[1],act)
                for mode in MODES:
                    if mode in found:continue
                    s=Search(m,mode,cfg);cost=s.score()
                    if cost==best:found[mode]=s.report(cost)
                    s.clear()
                if len(found)==3:
                    if stats is not None:stats.update(method='exact global projected-role relaxation attained',lower=best,classes=len(cls),activation_keys=len(m.K),local_tables=[len(c) for _,c in tables])
                    return found
    return None
