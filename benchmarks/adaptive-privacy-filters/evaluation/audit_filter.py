"""Exact verifier of all adaptive request strategies by backward induction."""
import json,re
from pathlib import Path
from fractions import Fraction as F

def require(ok,msg):
    if not ok:raise ValueError(msg)
def rational(x):
    require(type(x) is str and len(x)<=4096 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*)?',x) is not None,'invalid rational string')
    return F(x)
def load(path):
    p=Path(path);require(p.is_file() and not p.is_symlink() and p.stat().st_size<=16*1024**2,'missing or oversized result')
    def pairs(xs):
        d={}
        for k,v in xs:require(k not in d,'duplicate JSON key');d[k]=v
        return d
    return json.loads(p.read_text(),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite value')))

def measure(d,policy):
    require(type(policy) is list,'policy must be an array');table={}
    for row in policy:
        require(type(row) is dict and set(row)=={'node','choices'},'invalid policy row')
        i=row['node'];ch=row['choices'];require(type(i) is int and 0<=i<len(d['nodes']) and i not in table,'invalid or repeated node')
        require(type(ch) is list and all(type(x) is str for x in ch),'invalid mode choices');table[i]=ch
    prior=[F(x) for x in d['prior']];A=[F(b['alpha']) for b in d['budgets']];reached=set();utility=F(0)
    def leaf(p,q):return tuple(x for a in A for x in (max(0,p-a*q),max(0,q-a*p)))
    def walk(i,p,q,w):
        nonlocal utility
        require(i in table,'missing reachable node');require(i not in reached,'repeated transcript');reached.add(i)
        requests=d['nodes'][i]['requests'];require(len(table[i])==len(requests),'wrong request coverage');den=sum(r['weight'] for r in requests);risks=[]
        for r,key in zip(requests,table[i]):
            ms=[m for m in r['modes'] if m['id']==key];require(len(ms)==1,'unknown mode');m=ms[0];v=w*F(r['weight'],den)
            utility+=v*(p*prior[0]+q*prior[1])*m['reward']
            if not m['outcomes']:risks.append(leaf(p,q));continue
            z=[F(0)]*(2*len(A))
            for o in m['outcomes']:
                pp=p*F(o['p'][0]);qq=q*F(o['p'][1]);x=leaf(pp,qq) if o['next'] is None else walk(o['next'],pp,qq,v)
                for j,a in enumerate(x):z[j]+=a
            risks.append(tuple(z))
        return tuple(max(x[j] for x in risks) for j in range(2*len(A)))
    risk=walk(0,F(1),F(1),F(1));require(reached==set(table),'unreachable node in policy')
    errors=[];profiles=[]
    for j,group in enumerate(d.get('shared_modes',[])):
        chosen={table[i][k] for i,k in group if i in table}
        if len(chosen)>1:errors.append('inconsistent shared configuration '+str(j))
    for i,b in enumerate(d['budgets']):
        f,r=risk[2*i:2*i+2];profiles.append({'forward':str(f),'reverse':str(r)})
        if max(f,r)>F(b['delta']):errors.append('privacy budget '+str(i))
    return {'policy':sorted(policy,key=lambda x:x['node']),'privacy':profiles,'utility':str(utility)},errors

def verify(d,out,expected,measurements=None):
    m=measurements if measurements is not None else {};require(type(out) is dict and set(out)=={'policy','privacy','utility'},'invalid result fields');m['claimed_score']=out['utility'];r,e=measure(d,out['policy']);m['measured_score']=r['utility'];m['measured_audit']=r['privacy'];m['violations']=e
    require(rational(out['utility'])==F(r['utility']),'incorrect claimed utility');require(type(out['privacy']) is list and len(out['privacy'])==len(r['privacy']),'wrong profile count')
    for x,y in zip(out['privacy'],r['privacy']):
        require(type(x) is dict and set(x)=={'forward','reverse'},'wrong profile shape');require(all(rational(x[k])==F(y[k]) for k in y),'incorrect profile')
    require(not e,'; '.join(e));require(F(r['utility'])==F(expected),'feasible but suboptimal utility');return r
