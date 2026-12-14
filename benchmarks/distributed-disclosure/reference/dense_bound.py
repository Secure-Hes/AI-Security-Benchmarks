"""Exact first-round information relaxation for ordinary ledgers.

No case identifiers, stored scores, or generated-fixture knowledge. Each cell's
cost is the least common initial export plus fully informed optimal futures.
The bound is globally optimized over the entire admissible encoding space using
partition refinement. A full-policy evaluation must attain it, or the caller
falls back to unrestricted exact enumeration.
"""
import itertools as it
from functools import lru_cache
import numpy as np
BAD=10**15

@lru_cache(None)
def blocks(ids):
    """Partitions of the given identities into four nonempty reply cells."""
    if len(ids)<=4:return (tuple(1<<i for i in ids),)
    out=[]
    def rec(j,parts):
        if len(parts)+len(ids)-j<4:return
        if j==len(ids):
            if len(parts)==4:out.append(tuple(parts))
            return
        b=1<<ids[j]
        for k in range(len(parts)):
            nxt=list(parts);nxt[k]|=b;rec(j+1,nxt)
        if len(parts)<4:rec(j+1,parts+[b])
    rec(0,[])
    return tuple(out)

def root_arrays(m):
    zones=sorted({row[0] for row in m.meta[0]});n=len(m.A);w=len(m.B)
    vals={z:np.zeros((n,w,len(m.catalog[z])),dtype=np.int64) for z in zones}
    for state in m.root:
        i=state[0];z,x,y,*_=m.meta[0][i];arr=vals[z]
        for j,name in enumerate(m.catalog[z]):
            if arr[x,y,j]>=BAD:continue
            tr=m.step(0,(state,),name,())
            if tr is None:arr[x,y,j]=BAD;continue
            price,ns=tr;tail=m.single(1,i,ns[0][1],ns[0][4])
            arr[x,y,j]=min(BAD,int(arr[x,y,j])+price+tail)
    return zones,vals

def optimize_arrays(n,w,zones,vals):
    """Enumerate the global initial bits and exact four-cell reply refinements.
    For a fixed first-bit group, a reply table is a partition of its identities.
    The minimum over two reply tables and permitted question timing equals the
    minimum over assignments of the root question contexts to either table.
    For each subset of contexts we compute its best shared reply partition.
    """
    full=(1<<n)-1;wf=(1<<w)-1
    # Store all valid block costs once. An optimal refinement for 9 or 10
    # identities has at most six members per initial-bit group, hence blocks <=3.
    emasks=[sum(1<<i for i in p) for k in range(1,n-5+1) for p in it.combinations(range(n),k)]
    eids={a:[i for i in range(n) if a>>i&1] for a in emasks}
    wids={a:[i for i in range(w) if a>>i&1] for a in range(1,wf+1)}
    costs=np.zeros((len(zones),1<<w,1<<n),dtype=np.int64)
    for zi,z in enumerate(zones):
        for wm,ws in wids.items():
            aa=np.minimum(vals[z][:,ws,:].sum(axis=1),BAD)
            for em,es in eids.items():costs[zi,wm,em]=min(BAD,int(aa[es,:].sum(axis=0).min()))
    best=[None]*3
    for cm in range(0,1<<w,2):
        west=[wf^cm,cm];contexts=[(zi,wm) for zi in range(len(zones)) for wm in west if wm]
        C=len(contexts);M=(1<<C)-1
        # Context-subset indicator matrix. All feasible question assignments
        # are included; swapping the names of both questions is redundant.
        indicator=np.array([[(s>>j)&1 for j in range(C)] for s in range(1<<C)],dtype=np.int64)
        zmask=[sum(1<<j for j,(z,_) in enumerate(contexts) if z==zi) for zi in range(len(zones))]
        ci=np.array([sum(zmask[zi] for zi in range(len(zones)) if mask>>zi&1) for mask in range(1<<len(zones))],dtype=np.int64)
        # Compute every east group once per west split, then use it in the
        # complementary first-bit assignment.
        tables={}
        def table(em):
            if em in tables:return tables[em]
            ids=tuple(i for i in range(n) if em>>i&1);ps=blocks(ids)
            ix=np.asarray(ps,dtype=np.int64)
            a=np.array([costs[zi,wm,ix].sum(axis=1) for zi,wm in contexts],dtype=np.int64).T
            summed=a@indicator.T
            arg=summed.argmin(axis=0);val=summed[arg,np.arange(1<<C)]
            tables[em]=(ps,val,arg)
            return tables[em]
        for fm in range(0,1<<n,2):
            if not (4<=fm.bit_count()<=n-4):continue
            g0,g1=full^fm,fm
            p0,v0,a0=table(g0);p1,v1,a1=table(g1)
            def combine(v,allowed):
                x=v[allowed]+v[M^allowed];idx=int(x.argmin());return int(x[idx]),int(allowed[idx])
            all_masks=np.arange(1<<C,dtype=np.int64)
            ad0,s0=combine(v0,all_masks);ad1,s1=combine(v1,all_masks)
            er,s=combine(v0+v1,all_masks)
            ci0,t0=combine(v0,ci);ci1,t1=combine(v1,ci)
            for mode,(cost,splits) in enumerate(((ad0+ad1,(s0,s1)),(er,(s,s)),(ci0+ci1,(t0,t1)))):
                if best[mode] is not None and cost>=best[mode][0]:continue
                r0=[0]*n;r1=[0]*n
                for pp,aa,sub in ((p0,a0,splits[0]),(p1,a1,splits[1])):
                    for rr,mask in ((r0,sub),(r1,M^sub)):
                        for lab,block in enumerate(pp[int(aa[mask])]):
                            for i in range(n):
                                if block>>i&1:rr[i]=lab
                cfg=(tuple(fm>>i&1 for i in range(n)),tuple(cm>>i&1 for i in range(w)),tuple(r0),tuple(r1),())
                best[mode]=(cost,cfg)
    return best

def solve_large(m,Search,stats=None):
    zones,vals=root_arrays(m)
    opt=optimize_arrays(len(m.A),len(m.B),zones,vals)
    result={};measured={}
    for mode,(bound,cfg) in zip(('adaptive','early','lab_independent'),opt):
        search=Search(m,mode,cfg);value=search.score();measured[mode]=value
        if value!=bound:
            search.clear();return None
        result[mode]=search.report(value);search.clear()
    if stats is not None:stats.update(method='root relaxation globally minimized; full policy attains every bound',relaxed_bounds={mode:v[0] for mode,v in zip(result,opt)},costs=measured,collapsed_histories=m.H)
    return result
