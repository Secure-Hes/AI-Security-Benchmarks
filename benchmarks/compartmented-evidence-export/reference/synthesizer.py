#!/usr/bin/env python3
"""Input-driven exact synthesis over evidence closures and information states."""
from collections import defaultdict
from functools import lru_cache
import itertools as it
import json,sys

MODES=('adaptive','early','lab_independent')
INF=10**30

@lru_cache(None)
def partitions(n,k,finest=False):
    def rec(p):
        if len(p)==n:
            if not finest or len(set(p))==min(n,k): yield p
            return
        for v in range(min(k,max(p,default=-1)+2)): yield from rec(p+(v,))
    return tuple(rec(()))

@lru_cache(None)
def replies(f,finest):
    groups=[tuple(i for i,a in enumerate(f) if a==b) for b in sorted(set(f))]
    out=[]
    for ps in it.product(*(partitions(len(g),4,finest) for g in groups)):
        v=[0]*len(f)
        for g,p in zip(groups,ps):
            for i,z in zip(g,p):v[i]=z
        out.append(tuple(v))
    return tuple(out)

class EvidenceModel:
    def __init__(self,d):
        self.d=d;self.H=len(d['histories']);self.T=len(d['histories'][0]['rounds']);self.W=[h['weight'] for h in d['histories']]
        self.labels=d.get('protected');self.hideperm=d.get('concealed_warrants',0);self.hidetags=d.get('concealed_tags',0);self.role='roles' in d
        self.dynamic=any(any(r.get('receipt_sources',[0,0])) for h in d.get('roles',[]) for r in h)
        self.A=sorted({e['lab'] for h in d['histories'] for e in h['rounds']});self.B=sorted({e['reviewer'] for h in d['histories'] for e in h['rounds']})
        self.K=sorted({(o,t,v) for h in d.get('roles',[]) for t,r in enumerate(h) for o,v in r['views'].items()});ki={k:i for i,k in enumerate(self.K)}
        lineage=sorted({(o,l) for h in d.get('roles',[]) for r in h for a in r['approvals'].values() for o,b,l in a});li={k:i for i,k in enumerate(lineage)}
        fs=d['fragments'];self.forbidden=[tuple(h['forbidden']) for h in d['histories']]
        @lru_cache(None)
        def descend(i):
            mask=1<<i
            for j in fs[i]['requires']:mask|=descend(j)
            return mask
        def bits(mask):
            while mask:
                b=mask&-mask;mask-=b;yield b.bit_length()-1
        self.catalog={};cl={}
        for dest,menu in d['recipients'].items():
            self.catalog[dest]=(None,*sorted(menu))
            for name,b in menu.items():
                mask=0;scope=0;claims=0
                for i in b['roots']:mask|=descend(i)
                for i in bits(mask):scope|=fs[i]['compartment'];claims|=fs[i]['claims']
                cl[dest,name]=(mask,scope,claims,b['fee'])
        self.meta=[];self.choices=[];self.receipts=[];self.prior=[];effective=set()
        for t in range(self.T):
            meta=[];choices=[];receipt=[];prior=[]
            for i,h in enumerate(d['histories']):
                e=h['rounds'][t];dest=e['recipient'];r=d['roles'][i][t] if self.role else None
                if r is not None:
                    rep=r['reporter'];k=ki[rep,t,r['views'][rep]];e0,e1=r['evidence']
                    ap={p:tuple((ki[o,t,r['views'][o]],b,1<<li[o,l]) for o,b,l in vals) for p,vals in r['approvals'].items()}
                    if e0!=e1 or (e0 and r.get('receipt_sources',[0,0])[0]) or (e1 and r.get('receipt_sources',[0,0])[1]):effective.add(k)
                    effective.update(j for vals in ap.values() for j,b,l in vals)
                else:rep=None;k=e0=e1=0;ap=None
                receipt.append(tuple(r.get('receipt_sources',[0,0])) if r is not None else (0,0));prior.append(e.get('prior_tags',{}))
                meta.append((dest,self.A.index(e['lab']),self.B.index(e['reviewer']),None,rep,k,e0,e1,ap))
                loss=sum(e['demand']);options={None:(loss,0,0)}
                for name in self.catalog[dest][1:]:
                    mask,scope,claims,fee=cl[dest,name]
                    if mask&~e['present'] or scope&~e['allowed']:continue
                    price=fee+loss-sum(e['demand'][j] for j in bits(claims))
                    need=sum(1<<j for j,mask2 in enumerate(e['warrant_sources']) if mask&mask2)
                    tags=sum(1<<j for j,mask2 in enumerate(e['tag_sources']) if mask&mask2)
                    if any(tags&f==f for f in self.forbidden[i]):continue
                    options[name]=(price,need,tags)
                choices.append(options)
            self.meta.append(meta);self.choices.append(choices);self.receipts.append(receipt);self.prior.append(prior)
        self.effective=tuple(sorted(effective));self.root=tuple((i,0,0,0,3) for i in range(self.H))
        self.single=lru_cache(None)(self._single)

    def step(self,t,states,name,act=None,privacy=True):
        total=0;nxt=[];union=0;common_tags=self.hidetags
        for i,tags,l0,l1,av in states:
            opt=self.choices[t][i].get(name)
            if opt is None:return None
            cost,need,added=opt
            if need&~av or self.prior[t][i].get(name,0)&~tags:return None
            tags|=added;common_tags&=tags
            if any(tags&f==f for f in self.forbidden[i]):return None
            if act is not None and self.role and name is not None:
                ap=self.meta[t][i][8]
                if name not in ap:return None
                for key,b,lock in ap[name]:
                    if act[key]!=b:return None
                    if b:
                        if l0&lock:return None
                        l1|=lock
                    else:
                        if l1&lock:return None
                        l0|=lock
            av&=~need;union|=av;total+=cost*self.W[i];nxt.append((i,tags,l0,l1,av))
        if act is not None and privacy and (self.hideperm&~union or common_tags):return None
        return total,tuple(nxt)

    def status(self,t,state,act):
        i,tags,*_=state;row=self.meta[t][i];b=act[row[5]];return int(row[6+b] and not self.receipts[t][i][b]&~tags)

    def _single(self,t,i,tags=0,av=3):
        # Perfect-information relaxation drops role and transcript constraints,
        # but preserves fragment closure, warrants and cumulative inference safety.
        if t==self.T:return 0
        best=INF
        for name in self.choices[t][i]:
            tr=self.step(t,((i,tags,0,0,av),),name)
            if tr is None:continue
            cost,ns=tr
            if cost<best:best=min(best,cost+self.single(t+1,i,ns[0][1],ns[0][4]))
        return best

    def role_bound(self,act):
        @lru_cache(None)
        def one(t,state):
            if t==self.T:return 0
            best=INF
            for name in self.choices[t][state[0]]:
                tr=self.step(t,(state,),name,act,False)
                if tr is None:continue
                cost,ns=tr
                if cost<best:best=min(best,cost+one(t+1,ns[0]))
            return best
        result=sum(one(0,state) for state in self.root);one.cache_clear();return result

    def privacy(self,g):return self.labels is None or len({self.labels[s[0]] for s in g})==2
    def first_ok(self,f,c):
        if self.labels is None:return True
        groups=defaultdict(set)
        for i in range(self.H):groups[tuple((row[i][0],row[i][4],f[row[i][1]],c[row[i][2]]) for row in self.meta)].add(self.labels[i])
        return all(len(ls)==2 for ls in groups.values())
    def activations(self):
        for bits in it.product((0,1),repeat=len(self.effective)):
            act=[0]*len(self.K)
            for k,b in zip(self.effective,bits):act[k]=b
            yield tuple(act)
    def mandatory(self,f,c,act):
        paths=[]
        for i in range(self.H):
            path=[]
            for row in self.meta:
                dest,x,y,_,rep,k,v0,v1,_=row[i]
                path.append(((dest,rep,f[x],c[y]) if self.dynamic else (dest,rep,v1 if act[k] else v0,f[x],c[y])) if self.role else (dest,f[x],c[y]))
            paths.append(tuple(path))
        return tuple(paths)
    def relevant(self,paths):
        pairs=set()
        for t in range(self.T):
            g=defaultdict(set)
            for i,p in enumerate(paths):g[p[:t+1]].add(self.meta[t][i][1])
            for members in g.values():pairs.update(it.combinations(sorted(members),2))
        return tuple(sorted(pairs))
    def reply_options(self,rr,paths,mode):
        first=defaultdict(list)
        for i,p in enumerate(paths):
            v=p[0];key=v if mode=='adaptive' else v[:-2]+(v[-1],) if mode=='early' else v[:-1]
            first[key].append(i)
        groups=list(first.values());all_good=(1<<len(groups))-1
        if self.labels is None or self.dynamic:return [(r,all_good) for r in rr],all_good
        out=[]
        for r in rr:
            good=0
            for j,g in enumerate(groups):
                checks=defaultdict(set)
                for i in g:checks[(paths[i],r[self.meta[0][i][1]])].add(self.labels[i])
                if all(len(x)==2 for x in checks.values()):good|=1<<j
            out.append((r,good))
        return out,all_good
    def configurations(self,best):
        finest=self.labels is None and self.hideperm==0 and self.hidetags==0
        acts=tuple(self.activations());bounds={}
        if self.role:
            bounds={a:self.role_bound(a) for a in acts};acts=tuple(sorted(acts,key=lambda a:bounds[a]))
        def allowed(a):return not self.role or any(v>bounds[a] for v in best.values())
        if finest and len(self.A)<=8:
            f=tuple(i//4 for i in range(len(self.A)));r=tuple(i%4 for i in range(len(self.A)))
            for c in partitions(len(self.B),2,False):
                for act in acts:
                    if allowed(act):yield (f,c,r,r,act),MODES
            return
        fs=sorted(partitions(len(self.A),2,False),key=lambda x:-sum(x)*(len(x)-sum(x)))
        cs=sorted(partitions(len(self.B),2,False),key=lambda x:-sum(x)*(len(x)-sum(x)))
        for f in fs:
            if finest and len(self.A)>8 and not 4<=sum(f)<=len(self.A)-4:continue
            raw=replies(f,finest)
            for c in cs:
                if not self.first_ok(f,c):continue
                for act in acts:
                    if not allowed(act):continue
                    paths=self.mandatory(f,c,act)
                    if self.labels is not None:
                        labs=defaultdict(set)
                        for i,p in enumerate(paths):labs[p].add(self.labels[i])
                        if any(len(x)!=2 for x in labs.values()):continue
                    relevant=self.relevant(paths);seen=set();rr=[]
                    for r in raw:
                        sig=tuple(r[a]==r[b] for a,b in relevant)
                        if sig not in seen:seen.add(sig);rr.append(r)
                    val=[self.reply_options(rr,paths,mode) for mode in MODES]
                    grouped=defaultdict(list)
                    for j,r in enumerate(rr):grouped[tuple(entries[j][1] for entries,_ in val)].append(j)
                    gs=list(grouped.items());goods=tuple(g for _,g in val)
                    for u,(sig1,ix) in enumerate(gs):
                        for v in range(u,len(gs)):
                            sig2,jx=gs[v];modes=tuple(mode for mode,g,a,b in zip(MODES,goods,sig1,sig2) if a|b==g)
                            if not modes:continue
                            for i in ix:
                                for j in jx:
                                    if u==v and j<i:continue
                                    if not allowed(act):break
                                    yield (f,c,rr[i],rr[j],act),modes

class Controller:
    def __init__(self,m,mode,config):
        self.m=m;self.mode=mode;self.f,self.c,self.r0,self.r1,self.act=config
        self.value=lru_cache(None)(self._value);self.ask=lru_cache(None)(self._ask);self.choose=lru_cache(None)(self._choose)
        self.classes=None
        if m.labels is not None or m.hideperm or m.hidetags:
            paths=m.mandatory(self.f,self.c,self.act);self.classes=[]
            for t in range(m.T+1):
                mapping={};self.classes.append(tuple(mapping.setdefault(p[t:],len(mapping)) for p in paths))
    def future_ok(self,t,g):
        if self.classes is None:return True
        labs=defaultdict(set);av=defaultdict(int);tags=defaultdict(lambda:self.m.hidetags)
        for i,disclosed,_,_,p in g:
            k=self.classes[t][i]
            if self.m.labels is not None:labs[k].add(self.m.labels[i])
            av[k]|=p;tags[k]&=disclosed
        return all(len(v)==2 for v in labs.values()) and all(not self.m.hideperm&~v for v in av.values()) and not any(tags.values())
    def groups(self,t,states):
        g=defaultdict(list)
        for state in states:
            i=state[0];dest,x,y,_,rep,k,m0,m1,ap=self.m.meta[t][i];a=self.f[x];b=self.c[y];base=(dest,rep,self.m.status(t,state,self.act)) if self.m.role else (dest,)
            key=base+((a,b) if self.mode=='adaptive' else (b,) if self.mode=='early' else (a,));g[key].append((state,base+(a,b)))
        return tuple((key,tuple(items)) for key,items in g.items())
    def cells(self,t,g,q):
        out=defaultdict(list);r=self.r0 if q==0 else self.r1
        for state,b in g:
            out[b+(r[self.m.meta[t][state[0]][1]],)].append(state)
        return tuple((key,tuple(items)) for key,items in out.items())
    def _value(self,t,states):
        if t==self.m.T:return 0
        total=0
        for key,g in self.groups(t,states):
            v,q=self.ask(t,key,g)
            if v>=INF:return INF
            total+=v
        return total
    def _ask(self,t,key,g):
        best=INF;qbest=None
        for q in (0,1):
            cost=0
            for cell,states in self.cells(t,g,q):
                if not self.m.privacy(states):cost=INF;break
                v,_=self.choose(t,key[0],states);cost+=v
                if cost>=best:break
            if cost<best:best,qbest=cost,q
        return best,qbest
    def _choose(self,t,dest,g):
        best=INF;choice=None;candidates=[]
        # Intersect domain-specific legal bundles before testing cumulative state.
        names=set(self.m.choices[t][g[0][0]])
        for state in g[1:]:names.intersection_update(self.m.choices[t][state[0]])
        for name in self.m.catalog[dest]:
            if name not in names:continue
            tr=self.m.step(t,g,name,self.act)
            if tr is None:continue
            cost,ns=tr
            if not self.future_ok(t+1,ns):continue
            lb=cost+sum(self.m.single(t+1,i,tags,av) for i,tags,_,_,av in ns)
            candidates.append((lb,cost,ns,name))
        candidates.sort(key=lambda v:v[0])
        for lb,cost,ns,name in candidates:
            if lb>=best:break
            total=cost+self.value(t+1,ns)
            if total<best:best,choice=total,name
        return best,choice
    def score(self):
        if not self.future_ok(0,self.m.root):return INF
        return self.value(0,self.m.root)
    def tree(self,t,states):
        if t==self.m.T:return None
        out=[]
        for key,g in self.groups(t,states):
            _,q=self.ask(t,key,g);branches=[]
            for cell,sg in self.cells(t,g,q):
                _,name=self.choose(t,key[0],sg);cost,ns=self.m.step(t,sg,name,self.act);branches.append(dict(observation=list(cell),bundle=name,next=self.tree(t+1,ns)))
            out.append(dict(key=list(key),question=q,branches=branches))
        return out
    def report(self,cost):
        out=dict(cost=cost,encoding={'lab':dict(zip(self.m.A,self.f)),'reviewer':dict(zip(self.m.B,self.c)),'reply':{a:[self.r0[i],self.r1[i]] for i,a in enumerate(self.m.A)}},tree=self.tree(0,self.m.root))
        if self.m.role:out['activation']=[[list(k),b] for k,b in zip(self.m.K,self.act)]
        return out
    def clear(self):self.value.cache_clear();self.ask.cache_clear();self.choose.cache_clear()

def collapse(d):
    new=dict(d);new['histories']=[]
    if 'roles' in d:new['roles']=[]
    if 'protected' in d:new['protected']=[]
    by={}
    for i,h in enumerate(d['histories']):
        role=d['roles'][i] if 'roles' in d else None;lab=d['protected'][i] if 'protected' in d else None
        key=json.dumps([h['rounds'],h['forbidden'],role,lab],sort_keys=True,separators=(',',':'))
        if key in by:new['histories'][by[key]]['weight']+=h['weight'];continue
        by[key]=len(new['histories']);new['histories'].append(dict(h))
        if 'roles' in d:new['roles'].append(role)
        if 'protected' in d:new['protected'].append(lab)
    return new

def optimize(d,stats=None):
    m=EvidenceModel(collapse(d));lower=sum(m.single(0,i) for i in range(m.H))
    if len(m.A)>8 and not (m.labels or m.hideperm or m.hidetags or m.role):
        from dense_bound import solve_large
        result=solve_large(m,Controller,stats)
        if result is not None:return result
    if m.role and m.labels:
        if m.dynamic:
            from receipt_bound import solve_receipts
            result=solve_receipts(m,Controller,stats)
        else:
            from witness_bound import try_pairs
            result=try_pairs(m,Controller,stats)
        if result is not None:return result
    best={mode:INF for mode in MODES};witness={};count=0;tested={mode:0 for mode in MODES}
    for cfg,modes in m.configurations(best):
        count+=1
        for mode in modes:
            if best[mode]==lower:continue
            s=Controller(m,mode,cfg);v=s.score();tested[mode]+=1;s.clear()
            if v<best[mode]:best[mode]=v;witness[mode]=cfg
        if all(v==lower for v in best.values()):break
    if len(witness)!=3:raise ValueError('no feasible solution')
    out={}
    for mode in MODES:
        s=Controller(m,mode,witness[mode]);out[mode]=s.report(best[mode]);s.clear()
    if stats is not None:stats.update(method='exact canonical encoding and state search',configurations=count,evaluations=tested,relaxed_bound=lower,activation_keys=len(m.K),effective_activation_keys=len(m.effective),costs=best,collapsed_histories=m.H)
    return out
if __name__=='__main__':
    d=json.load(open(sys.argv[1],encoding='utf8'));ans=optimize(d);open(sys.argv[2],'w',encoding='utf8').write(json.dumps(ans,separators=(',',':'))+'\n')
