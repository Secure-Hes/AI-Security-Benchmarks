"""Forced-witness lower bound. Applies only if each complete mandatory public
trajectory has one concrete history of each label. The relaxed controller
knows that trajectory at the start; privacy forces one common action per
pair throughout. Enumerate the actual globally shared role assignments.
Accept a bound only if full, original information-state search attains it.
"""
from functools import lru_cache
from collections import defaultdict
import itertools as it
INF=10**30
MODES=('adaptive','early','lab_independent')

def classes(m):
    by=defaultdict(list)
    for i in range(m.H):by[tuple((r[i][0],r[i][4]) for r in m.meta)].append(i)
    if any(len(g)!=2 or m.labels[g[0]]==m.labels[g[1]] for g in by.values()):return None
    return tuple(tuple(g) for g in by.values())

def pair_value(m,a,b,act):
    if m.role:
        for row in m.meta:
            x,y=row[a],row[b]
            if x[6+act[x[5]]]!=y[6+act[y[5]]]:return INF
    @lru_cache(None)
    def dp(t,g):
        if t==m.T:return 0
        z=m.meta[t][g[0][0]][0];best=INF
        for name in m.catalog[z]:
            tr=m.step(t,g,name,act)
            if tr is None:continue
            cost,ns=tr
            if cost<best:best=min(best,cost+dp(t+1,ns))
        return best
    value=dp(0,((a,0,0,0,3),(b,0,0,0,3)));dp.cache_clear();return value

def partition(n,pairs,maxgroups):
    # Union-find forced equalities; retain the finest possible distinctions
    # within the symbol budget. These are witness heuristics, not pruning.
    group=list(range(n))
    for a,b in pairs:
        x,y=group[a],group[b];group=[x if j==y else j for j in group]
    mapping={};return tuple(mapping.setdefault(x,len(mapping))%maxgroups for x in group)

def try_pairs(m,Search,stats=None):
    if not m.labels or not m.role:return None
    cls=classes(m)
    if cls is None:return None
    # Role report equality is mandatory in a two-world class. Filter impossible
    # assignments before computing the exact relaxed cost.
    ranked=[];active=[];cache={}
    for a,b in cls:
        keys=set()
        for i in (a,b):
            for row in m.meta:
                x=row[i];keys.add(x[5]);keys.update(k for vals in x[8].values() for k,_,_ in vals)
        active.append(tuple(sorted(keys)))
    for act in m.activations():
        # Reject all assignments that violate mandatory reporter equality
        # before doing any costly per-pair dynamic programming.
        if any(x[6+act[x[5]]]!=y[6+act[y[5]]] for a,b in cls for row in m.meta for x,y in [(row[a],row[b])]):continue
        val=0
        for (a,b),ks in zip(cls,active):
            key=(a,b,tuple(act[k] for k in ks))
            if key not in cache:cache[key]=pair_value(m,a,b,act)
            val+=cache[key]
            if val>=INF:break
        if val<INF:ranked.append((val,act))
    if not ranked:return None
    ranked.sort();lower=ranked[0][0]
    zp=sorted(m.d['recipients']);pairs_by_zone={z:[] for z in zp};west=[];east=[]
    for a,b in cls:
        for row in m.meta:
            x,y=row[a],row[b];pairs_by_zone[x[0]].append((x[1],y[1]));east.append((x[1],y[1]));west.append((x[2],y[2]))
    f=partition(len(m.A),east,2);c=partition(len(m.B),west,2)
    found={}
    for val,act in ranked:
        if val!=lower:break
        for fm,cm in it.product((f,(0,)*len(f)),(c,(0,)*len(c))):
            for bits in it.product((0,1),repeat=len(zp)-1):
                qz=dict(zip(zp,(0,)+bits));rs=[]
                for q in (0,1):
                    # Reply labels can be reused separately within each first-bit group.
                    r=[0]*len(fm)
                    for bit in (0,1):
                        ids=[i for i,x in enumerate(fm) if x==bit];ind={i:k for k,i in enumerate(ids)}
                        pp=[(ind[a],ind[b]) for z in zp if qz[z]==q for a,b in pairs_by_zone[z] if a in ind and b in ind]
                        vals=partition(len(ids),pp,4)
                        for i,v in zip(ids,vals):r[i]=v
                    rs.append(tuple(r))
                cfg=(fm,cm,rs[0],rs[1],act)
                for mode in MODES:
                    if mode in found:continue
                    s=Search(m,mode,cfg);value=s.score()
                    if value==lower:found[mode]=s.report(value)
                    s.clear()
                if len(found)==3:
                    if stats is not None:stats.update(method='forced-pair public-trajectory relaxation attained',classes=len(cls),role_assignments=len(ranked),costs={k:v['cost'] for k,v in found.items()})
                    return found
    return None
