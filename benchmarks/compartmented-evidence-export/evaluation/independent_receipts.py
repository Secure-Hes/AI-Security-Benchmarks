"""Independent set-based dynamic programming and min-sum factor elimination.
Does not import the reference optimizer, its role search or frozen expected values.
Uses the independently implemented verifier transition for physical evidence custody.
"""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
from itertools import product
import copy,json,sys,time
import numpy as np
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'evaluation'))
from generate_ledgers import build,ids
from export_check import closure,mask_set,verify
INF=10**16

def keyset(d,indices):
    return tuple(sorted({(o,t,v) for i in indices for t,r in enumerate(d['roles'][i]) for o,v in r['views'].items()}))

def prepare(d):
    hist=d['histories'];cc={};data=[]
    for i,h in enumerate(hist):
        rows=[]
        for t,r in enumerate(h['rounds']):
            rec=d['roles'][i][t];reporter=rec['reporter'];rk=(reporter,t,rec['views'][reporter]);receipts=tuple(frozenset(mask_set(x)) for x in rec.get('receipt_sources',[0,0]));opts={}
            available=mask_set(r['present']);allowed=mask_set(r['allowed']);src=[mask_set(x) for x in r['tag_sources']];wsrc=[mask_set(x) for x in r['warrant_sources']]
            for name in (None,*d['recipients'][r['recipient']]):
                k=(r['recipient'],name)
                if k not in cc:cc[k]=closure(d,*k)
                fragments,scopes,claims,fee=cc[k]
                if not fragments<=available or not scopes<=allowed or name is not None and name not in rec['approvals']:continue
                need=frozenset(j for j,m in enumerate(wsrc) if fragments&m);added=frozenset(j for j,m in enumerate(src) if fragments&m);prior=frozenset(mask_set(r.get('prior_tags',{}).get(name,0)))
                approvals=tuple(((o,t,rec['views'][o]),b,(o,l)) for o,b,l in rec['approvals'].get(name,[]));cost=h['weight']*(fee+sum(v for j,v in enumerate(r['demand']) if j not in claims))
                opts[name]=(cost,need,added,prior,approvals)
            rows.append((r['recipient'],reporter,rk,tuple(rec['evidence']),receipts,opts))
        data.append(rows)
    return data,[tuple(frozenset(mask_set(f)) for f in h['forbidden']) for h in hist]

def solve_group(d,indices,act,prepared,force_pair=False):
    T=len(d['histories'][0]['rounds']);labels=d.get('protected');conceal=mask_set(d.get('concealed_warrants',0));ct=mask_set(d.get('concealed_tags',0));data,forbidden=prepared
    @lru_cache(None)
    def dp(t,states):
        if t==T:return 0
        groups=defaultdict(list)
        for i,avail,tags,locks in states:
            dest,o,rk,ev,receipts,opts=data[i][t];b=act[rk];status=int(ev[b] and receipts[b]<=tags)
            groups[dest,o,status].append((i,avail,tags,locks))
        if force_pair and len(groups)!=1:return INF
        total=0
        for (dest,_,_),ss in groups.items():
            if labels and len({labels[i] for i,*_ in ss})!=2:return INF
            best=INF;choices=set(data[ss[0][0]][t][5]);
            for i,*_ in ss[1:]:choices.intersection_update(data[i][t][5])
            for name in choices:
                new=[];cost=0
                for i,avail,tags,locks in ss:
                    c,need,added,prior,ap=data[i][t][5][name]
                    if not need<=avail or not prior<=tags:break
                    g=tags|added
                    if any(f<=g for f in forbidden[i]):break
                    l=dict(locks);valid=True
                    for k,b,j in ap:
                        if act[k]!=b or l.get(j,b)!=b:valid=False;break
                        l[j]=b
                    if not valid:break
                    new.append((i,avail-need,g,tuple(sorted(l.items()))));cost+=c
                if len(new)!=len(ss):continue
                if any(not any(j in a for _,a,_,_ in new) for j in conceal):continue
                if any(not any(j not in tags for _,_,tags,_ in new) for j in ct):continue
                if cost<best:best=min(best,cost+dp(t+1,tuple(new)))
            total+=best
            if total>=INF:return INF
        return total
    result=dp(0,tuple((i,frozenset((0,1)),frozenset(),()) for i in indices));dp.cache_clear();return result

def factor_min(factors):
    """Exact min-sum elimination over integer cost tensors; choose smallest
    induced scope at each step, not reference's bit enumeration."""
    factors=[(scope,table.copy()) for scope,table in factors];peak=0
    keys=set(k for scope,_ in factors for k in scope)
    while keys:
        def induced(k):return set().union(*(set(s) for s,_ in factors if k in s))
        k=min(keys,key=lambda k:(len(induced(k)),k));scope=tuple(sorted(induced(k)));peak=max(peak,len(scope))
        selected=[(s,a) for s,a in factors if k in s];factors=[(s,a) for s,a in factors if k not in s]
        total=np.zeros((2,)*len(scope),dtype=np.int64)
        for s,a in selected:total+=a.reshape(tuple(2 if v in s else 1 for v in scope));np.minimum(total,INF,out=total)
        axes=tuple(v for v in scope if v!=k);factors.append((axes,total.min(axis=scope.index(k))));keys.remove(k)
    return min(INF,sum(int(a) for _,a in factors)),peak

def certify(d):
    public=defaultdict(list)
    for i,h in enumerate(d['histories']):public[tuple((r['recipient'],d['roles'][i][t]['reporter']) for t,r in enumerate(h['rounds']))].append(i)
    paired=d.get('protected') and all(len(g)==2 and len({d['protected'][i] for i in g})==2 for g in public.values())
    if not paired:
        groups=[list(range(len(d['histories'])))]
        assert len({(r['lab'],r['reviewer']) for h in d['histories'] for r in h['rounds']})==1
    else:groups=list(public.values())
    factors=[];prepared=prepare(d);size=0
    for g in groups:
        kk=keyset(d,g);arr=np.empty((2,)*len(kk),dtype=np.int64)
        for bits in product((0,1),repeat=len(kk)):
            arr[bits]=solve_group(d,g,dict(zip(kk,bits)),prepared,force_pair=bool(paired))
        size+=arr.size;factors.append((kk,arr))
    cost,width=factor_min(factors)
    return dict(optimum=cost,independent_role_relaxation=sum(int(a.min()) for _,a in factors),factor_entries=size,induced_scope=width,pairs=len(groups),keys=len(keyset(d,range(len(d['histories'])))))

def change(d,kind):
    d=copy.deepcopy(d)
    if kind=='static-report':
        for h in d['roles']:
            for r in h:r.pop('receipt_sources',None)
    elif kind=='no-report':
        for h in d['roles']:
            for r in h:r['evidence']=[0,0]
    elif kind=='no-conceal-tags':d.pop('concealed_tags',None)
    elif kind=='no-prior':
        for h in d['histories']:
            for r in h['rounds']:r.pop('prior_tags',None)
    elif kind=='no-lock':
        for h in d['roles']:
            for t,r in enumerate(h):
                for ap in r['approvals'].values():
                    for a in ap:a[2]+=str(t)
    elif kind=='no-conceal-warrants':d.pop('concealed_warrants',None)
    elif kind=='no-mosaic':
        for h in d['histories']:h['forbidden']=[]
    else:raise ValueError(kind)
    return d

if __name__=='__main__':
    res={};cert=root/'results/certificates';s=time.monotonic()
    for name in ids()[29:]:
        t=time.monotonic();d=build(name);r=certify(d);a=json.loads((cert/(name+'.answer.json')).read_text());costs=verify(d,a);assert set(costs.values())=={r['optimum']},(name,costs,r)
        r['seconds']=time.monotonic()-t;r['verified_costs']=costs;res[name]=r;print(name,r,flush=True)
    ablations={'receipt-signal':'no-report','receipt-joint':'static-report','receipt-concealed':'no-conceal-tags','receipt-prior':'no-prior'}
    res['ablations']={}
    for name,kind in ablations.items():
        r=certify(change(build(name),kind));res['ablations'][name]={'change':kind,'cost':r['optimum']};print(name,kind,r,flush=True)
    # Binding interactions in one shared-role workload, certified separately.
    name='shared-custody-0'
    for kind in ('static-report','no-prior','no-conceal-tags','no-conceal-warrants','no-mosaic','no-lock'):
        r=certify(change(build(name),kind));res['ablations'][name+':'+kind]={'change':kind,'cost':r['optimum']};print(name,kind,r,flush=True)
    res['elapsed']=time.monotonic()-s;(cert/'independent_rerun.json').write_text(json.dumps(res,indent=2)+'\n')
