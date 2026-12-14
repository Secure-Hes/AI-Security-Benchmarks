"""Deterministic synthetic evidence ledgers, independently constructed."""
import hashlib,itertools,json,random
N=12
RAW=lambda j:4+j
SUMMARY=lambda j:16+j
ATTEST=lambda j:28+j
MASK=lambda xs:sum(1<<x for x in set(xs))
FULL=(1<<40)-1

def catalog():
    # Evidence provenance anchors, raw records, independently redacted extracts,
    # and attestations whose transitive dependencies must travel with them.
    f=[dict(requires=[],compartment=1<<j,claims=0) for j in range(4)]
    f += [dict(requires=[j%4],compartment=1,claims=1<<j) for j in range(N)]
    f += [dict(requires=[0],compartment=1,claims=1<<j) for j in range(N)]
    f += [dict(requires=[RAW(j),SUMMARY(j)],compartment=1,claims=0) for j in range(N)]
    return f

def bundle(roots,fee):return dict(roots=list(roots),fee=fee)
def ledger(recipients,tag_count=4,protected=False,conceal=0,roles=False):
    d=dict(claim_count=N,tag_count=tag_count,fragments=catalog(),recipients=recipients,histories=[])
    if protected:d['protected']=[]
    if conceal:d['concealed_warrants']=conceal
    if roles:d['roles']=[]
    return d

def event(recipient,x,y,demand,present=FULL,allowed=15,warrants=(0,0),tags=(0,0,0,0)):
    p=[0]*N
    for k,v in demand.items():p[k]=v
    return dict(recipient=recipient,lab='lab'+str(x),reviewer='review'+str(y),present=present,allowed=allowed,demand=p,warrant_sources=list(warrants),tag_sources=list(tags))
def add(d,rounds,weight,forbidden=(3,12),label=None,roles=None):
    d['histories'].append(dict(weight=weight,forbidden=list(forbidden),rounds=rounds))
    if 'protected' in d:d['protected'].append(('sealed-A','sealed-B')[label])
    if 'roles' in d:d['roles'].append(roles)
def role(views,reporter,evidence,approvals):return dict(views=views,reporter=reporter,evidence=list(evidence),approvals=approvals)

def dense(seed):
    rng=random.Random(seed);menus={};perms={}
    for z in range(3):
        name='audience'+str(z);p={f'find{i}':bundle([ATTEST(i) if i%3==0 else RAW(i)],rng.randrange(1,8)) for i in range(10)}
        pairs=rng.sample(list(itertools.combinations(range(10),2)),20)
        for a,b in pairs:p[f'joint{a}_{b}']=bundle([RAW(a),SUMMARY(b)],rng.randrange(6,19))
        p['brief-a']=bundle([SUMMARY(i) for i in rng.sample(range(10),4)],rng.randrange(14,22))
        p['brief-b']=bundle([SUMMARY(i) for i in rng.sample(range(10),4)],rng.randrange(14,22));assert len(p)==32
        menus[name]=p;v=list(range(10));rng.shuffle(v);w=list(range(10));rng.shuffle(w);perms[name]=(v,w)
    menus['custody']={
        'detail-A':bundle([ATTEST(10)],1),'excerpt-A':bundle([SUMMARY(10)],15),'second-A':bundle([RAW(10)],6),
        'detail-B':bundle([ATTEST(11)],2),'excerpt-B':bundle([SUMMARY(11)],14),'second-B':bundle([RAW(11)],5),
        'joint-summary':bundle([SUMMARY(10),SUMMARY(11)],20)}
    d=ledger(menus);source_mark=MASK(RAW(i) for i in (1,2,5,7,9));root_warrant=MASK(RAW(i) for i in range(10))
    for z in range(3):
      dest='audience'+str(z)
      for x in range(10):
       for y in range(4):
        target=perms[dest][y//2][x]
        for v in range(60):
            phase=(v+x+3*y+z)%2;w=[0,0];w[phase]=root_warrant
            tag=[0]*4;tag[phase]=source_mark
            present=FULL
            if v%7==0:present&=~(1<<RAW((target+v+1)%10))
            if v%13==0 and (target+2)%4:present&=~(1<<((target+2)%4))
            allowed=15 if v%17 or not (target+2)%4 else 15&~(1<<((target+2)%4))
            demands={target:31+rng.randrange(32)+(v%6)}
            second=(target+1+(x+v)%8)%10
            if v%3:demands[second]=rng.randrange(2,14)
            rounds=[event(dest,x,y,demands,present,allowed,w,tag)]
            for t in range(1,4):
                w=[0,0];w[1-phase]=MASK([ATTEST(10),ATTEST(11)]);w[phase]=MASK([RAW(10),RAW(11)])
                if t==1:w[phase]=MASK([RAW(11)])
                elif t==2:w[phase]=MASK([RAW(10)])
                tags=[0]*4;tags[1-phase]=MASK([ATTEST(10),ATTEST(11)])
                if t==1:dem={10:55}
                elif t==2:dem={11:53}
                else:dem={10:57,11:59}
                rounds.append(event('custody',(x+2*z+t+(v%3 if t==3 else 0))%10,(y+t+z)%4,dem,FULL,15,w,tags))
            add(d,rounds,rng.randrange(1,12),forbidden=(3,))
    assert len(d['histories'])==7200
    return d

def ordinary(seed,n,w,T,H,conceal=0):
    menus={};rng=random.Random(seed)
    for z in range(3):
        menu={f'primary{j}':bundle([ATTEST(j)],rng.randrange(1,8)) for j in range(4)}
        menu.update({f'abstract{j}':bundle([SUMMARY(j)],rng.randrange(7,15)) for j in range(4)})
        menu['two-findings']=bundle([RAW(0),RAW(1)],rng.randrange(6,12));menu['supplement']=bundle([RAW(2),SUMMARY(3)],rng.randrange(5,11));menus[f'division{z}']=menu
    d=ledger(menus,conceal=conceal)
    for i in range(H):
        rr=random.Random(seed*997+i*61);rounds=[]
        for t in range(T):
            x=(i+t*(1+i%3))%n;y=(i//max(1,n//2)+2*t)%w;z=(i//(2*n)+t)%3
            target=(x+y+rr.randrange(3)+t)%4;dem={target:rr.randrange(18,60)}
            if (i+t)%3==0:dem[(target+1)%4]=rr.randrange(7,22)
            avail=FULL&~(1<<rr.choice([RAW(j) for j in range(4)]+[1,2,3]))
            allowed=15 if (i+t)%4 else 15&~(1<<rr.choice((1,2,3)))
            phase=(i+t+z)%2;ws=[0,0];ws[phase]=MASK(ATTEST(j) for j in range(4));ws[1-phase]=MASK(RAW(j) for j in range(4) if (j+i+t)%3==0)
            ts=[MASK([RAW((target+1)%4)]),MASK([RAW(target)]),MASK([ATTEST((target+2)%4)]),MASK([SUMMARY((target+3)%4)])]
            rounds.append(event(f'division{z}',x,y,dem,avail,allowed,ws,ts))
        add(d,rounds,rr.randrange(1,10))
    return d

def crossed(seed,n=4,w=4,T=3,conceal=0,roles=False):
    """Crossed incident witnesses with distinct material, permits and approvals."""
    rng=random.Random(seed);half=n//2;menus={}
    for z in range(3):
        menu={f'detailed{j}':bundle([ATTEST(j)],rng.randrange(1,5)) for j in range(4)}
        menu.update({f'digest{j}':bundle([SUMMARY(j)],rng.randrange(8,16)) for j in range(4)})
        menu['joint-ab']=bundle([SUMMARY(0),SUMMARY(1)],17);menu['joint-cd']=bundle([SUMMARY(2),SUMMARY(3)],17)
        menus[f'vault{z}']=menu
    d=ledger(menus,protected=True,conceal=conceal,roles=roles)
    for z in range(3):
      for k in range(half):
       for y in range(w):
        for lab in range(2):
            rounds=[];records=[];rr=random.Random(seed+z*271+k*77+y*19+lab*113)
            for t in range(T):
                x=k if lab==0 else half+(k+(z+y+t)%half)%half
                if t:x=(x+t)%n
                target=(k+y+z+t)%4;dem={target:24+rr.randrange(27)}
                if (lab+t+k)%3==0:dem[(target+2)%4]=8+rr.randrange(8)
                allowed=15 if (lab+y+t)%3 else 15&~(1<<((target+1)%3+1));present=FULL
                if (lab+k+t)%4==0:present&=~(1<<RAW((target+1)%4))
                phase=(lab+k+t+y)%2;ws=[0,0];ws[phase]=MASK(ATTEST(j) for j in range(4));ts=[MASK([RAW(target)]),MASK([ATTEST((target+1)%4)]),MASK([SUMMARY((target+2)%4)]),MASK([RAW((target+3)%4)])]
                dest=f'vault{(z+t)%3}';rounds.append(event(dest,x,(y+t)%w,dem,present,allowed,ws,ts))
                if roles:
                    views={'custodian':'intake','examiner':'shift'}
                    evidence=[(k+y+t)%2,(k+y+t+lab)%2 if (z+t)%3==0 else (k+z+t)%2]
                    ap={b:[] for b in menus[dest] if not b.startswith('detailed')}
                    for j in range(4):ap[f'detailed{j}']=[['custodian',(k+t+j)%2,'source-chain'],['examiner',(z+y+j)%2,'case-file']]
                    records.append(role(views,'custodian',evidence,ap))
            add(d,rounds,rng.randrange(1,9),label=lab,roles=records)
    return d

def pair_roles(seed,n=8,T=3):
    rng=random.Random(seed);half=n//2;menus={}
    for z in range(4):
        menu={f'signed{j}':bundle([ATTEST(j)],1+j%3) for j in range(6)}
        menu.update({f'summary{j}':bundle([SUMMARY(j)],9+j%3) for j in range(6)})
        for a,b in itertools.combinations(range(6),2):menu[f'joined{a}_{b}']=bundle([RAW(a),SUMMARY(b)],rng.randrange(7,17))
        for j in range(5):menu[f'composite{j}']=bundle([ATTEST(j),SUMMARY(j+1)],rng.randrange(3,11))
        assert len(menu)==32;menus[f'channel{z}']=menu
    d=ledger(menus,protected=True,conceal=3,roles=True)
    for z in range(4):
     for k in range(half):
      for g in range(2):
       for lab in range(2):
        rounds=[];records=[]
        path=[z,(k+z)%4,(g+z)%4]+[(k+g+t+z)%4 for t in range(3,T)]
        for t in range(T):
            dest=f'channel{path[t]}';x=k if lab==0 else half+(k+(path[t]%2))%half;y=2*g+lab
            target=(k+g+t)%6;dem={target:25+((k+g+t)%4)*3}
            if t==T-1:dem[(target+1)%6]=12+(k%3)*3
            phase=(k+g+t+lab)%2;ws=[0,0];ws[phase]=MASK(ATTEST(j) for j in range(6))
            tags=[MASK([RAW(target)]),MASK([RAW((target+1)%6)]),MASK([ATTEST((target+2)%6)]),MASK([SUMMARY((target+3)%6)])]
            present=FULL if lab==0 else FULL&~(1<<RAW((target+3)%6));allowed=15
            rounds.append(event(dest,x,y,dem,present,allowed,ws,tags))
            views={'custodian':'intake','auditor':'lane'+str(g)}
            evidence=[(k+g)%2,(k+g+lab)%2 if (z+t)%4==0 else (k+t)%2]
            ap={}
            for p in menus[dest]:
                if p.startswith('signed'):ap[p]=[['custodian',(z+t+int(p[-1]))%2,'evidence-chain']]
                elif p.startswith('joined'):ap[p]=[['auditor',(k+t)%2,'custody-index']]
                elif p.startswith('composite'):ap[p]=[['custodian',(k+g+t)%2,'evidence-chain'],['auditor',(z+t)%2,'custody-index']]
                else:ap[p]=[]
            records.append(role(views,'custodian',evidence,ap))
        add(d,rounds,rng.randrange(1,9),label=lab,roles=records)
    return d

def control(kind,seed=1,relax=False):
    menus={'archive':{'signed-A':bundle([ATTEST(0)],1),'summary-A':bundle([SUMMARY(0)],4),'raw-B':bundle([RAW(1)],1),'summary-B':bundle([SUMMARY(1)],15),'paired':bundle([ATTEST(0),RAW(1)],2)}}
    if kind=='mosaic':
        d=ledger(menus);events=[event('archive',0,0,{0:20},tags=(1<<RAW(0),0,0,0)),event('archive',0,0,{1:30},tags=(0,1<<RAW(1),0,0))]
        add(d,events,1,forbidden=() if relax else (3,));return d
    if kind=='prerequisite':
        d=ledger(menus);present=FULL if relax else FULL&~(1<<1)
        add(d,[event('archive',0,0,{1:30},present),event('archive',0,0,{0:20})],1,forbidden=());return d
    if kind=='scope':
        d=ledger(menus);allowed=15 if relax else 13
        add(d,[event('archive',0,0,{1:30},allowed=allowed),event('archive',0,0,{0:20})],1,forbidden=());return d
    if kind=='protected':
        d=ledger(menus,protected=not relax)
        for label in (0,1):
            events=[event('archive',label,0,{0:20}),event('archive',label,0,{label:30})]
            add(d,events,1+label,forbidden=(),label=label)
        return d
    if kind in ('warrant','conceal','lineage','gated','joint'):
        gated=kind in ('lineage','gated','joint');conf=kind in ('conceal','joint');prot=kind in ('protected','joint')
        d=ledger(menus,protected=prot and not relax,conceal=3 if conf and not relax else 0,roles=gated)
        for i in range(4):
            label=i%2;phase=i%2;x=i//2;y=i//2;rec=[]
            w=[0,0];w[phase]=MASK([ATTEST(0),RAW(1)])
            if relax and kind=='warrant':w=[0,0]
            ts=(1<<RAW(0),0,0,0);e=[event('archive',x,y,{0:20},warrants=w,tags=ts)]
            w2=[0,0];w2[phase if kind=='warrant' else 1-phase]=MASK([RAW(1)])
            e.append(event('archive',x if kind!='protected' else label,y,{1:30},warrants=w2,tags=(0,1<<RAW(1),0,0)))
            if kind=='joint':e.append(event('archive',x,y,{0:22},warrants=w,tags=ts))
            if gated:
                for t,_ in enumerate(e):
                    v={'custodian':'shared'};evid=[x,(label if kind!='lineage' else x)]
                    aps={'signed-A':[['custodian',0,'chain' if not(relax and kind=='lineage') else 'chain'+str(t)]], 'summary-A':[], 'raw-B':[['custodian',1,'chain' if not(relax and kind=='lineage') else 'chain'+str(t)]], 'summary-B':[], 'paired':[['custodian',1,'chain']]}
                    if relax and kind=='gated':evid=[x,x]
                    rec.append(role(v,'custodian',evid,aps))
            add(d,e,1+i//2,forbidden=(3,) if kind=='joint' else (),label=label,roles=rec)
        return d
    raise ValueError(kind)

def receipt_control(kind):
    menus={'intake':{'raw':bundle([RAW(0)],1),'summary':bundle([SUMMARY(0)],6)},
           'close':{'supplement':bundle([RAW(1)],1),'abstract':bundle([SUMMARY(1)],9)}}
    d=ledger(menus,tag_count=4,protected=kind in ('joint','concealed'),roles=True)
    if kind in ('joint','concealed'):d['concealed_tags']=1
    for label in (0,1):
        tags=[MASK([RAW(0)]) if label==0 or kind=='concealed' else 0,MASK([SUMMARY(0)]),0,0]
        e0=event('intake',0,0,{0:30},tags=tags)
        e1=event('close',0,0,{1:40},tags=(0,0,0,0))
        rr=[role({'custodian':'shared'},'custodian',[0,0],{'raw':[],'summary':[]}),
            role({'custodian':'shared'},'custodian',[1,0],{'supplement':[['custodian',0,'continuity']],'abstract':[]})]
        if kind=='signal':
            e1['present']=FULL if label==0 else FULL&~(1<<RAW(1))
            rr[1]['approvals']['supplement']=[];rr[1]['receipt_sources']=[1,0]
        elif kind=='prior':
            e1['prior_tags']={'supplement':2}
        elif kind=='joint':
            rr[1]['receipt_sources']=[1,0]
        elif kind=='concealed':
            rr[1]['approvals']['supplement']=[]
        add(d,[e0,e1],1+label,forbidden=(),label=label,roles=rr)
    return d

def shared_receipts(seed,views=3,labs=6,T=4):
    """Shared custody decisions across distinct protected witness pairs.
    Role-dependent receipts are functions of earlier actual fragment exports.
    """
    rng=random.Random(seed);menus={}
    for z in range(4):
        menu={f'raw{j}':bundle([RAW(j)],rng.randint(1,4)) for j in range(3)}
        menu.update({f'summary{j}':bundle([SUMMARY(j)],rng.randint(9,15)) for j in range(3)})
        menu.update({f'signed{j}':bundle([ATTEST(j)],rng.randint(2,6)) for j in range(3)})
        menu['dual']=bundle([SUMMARY(0),SUMMARY(1)],19)
        menus['compartment'+str(z)]=menu
    d=ledger(menus,tag_count=6,protected=True,conceal=3,roles=True);d['concealed_tags']=16
    for z in range(4):
      for k in range(labs):
        route=[z,(z+k%4)%4,(z+k//4)%4,(z+k+1)%4][:T]
        rr=random.Random(seed*1009+z*73+k*173)
        data=[]
        for t in range(T):
            target=rr.randrange(3);secondary=(target+1+rr.randrange(2))%3
            va=(k+z+t+rr.randrange(views))%views;vb=(k+2*z+t+rr.randrange(views))%views
            a=rr.randrange(2);b=rr.randrange(2);line=rr.randrange(2)
            data.append((target,secondary,va,vb,a,b,line,rr.randrange(28,57),rr.randrange(4,17),rr.randrange(2)))
        for label in (0,1):
            rounds=[];records=[]
            for t,(target,secondary,va,vb,a,b,line,priority,extra,swap) in enumerate(data):
                dest='compartment'+str(route[t]);phase=(k+z+t+label)%2
                tags=[0]*6
                tags[phase]=MASK([RAW(target)])
                tags[2]=MASK([SUMMARY(target)])
                tags[3]=MASK([ATTEST(secondary)])
                if label==(k+t)%2:tags[4]=MASK([RAW(secondary)])
                tags[5]=MASK([SUMMARY(secondary)])
                w=[0,0];w[phase]=MASK([RAW(target)]);w[1-phase]=MASK([ATTEST(secondary)])
                allowed=15;present=FULL
                if (k+t+label+z)%7==0:present&=~(1<<RAW(secondary))
                dem={target:priority,secondary:extra}
                e=event(dest,(k+t)%labs,(z+t)%4,dem,present,allowed,w,tags)
                if t>0:e['prior_tags']={f'signed{target}':4 if swap==0 else 32}
                view={'custodian':f'lane{va}','examiner':f'bench{vb}'}
                ap={}
                for name in menus[dest]:
                    if name.startswith('summary') or name=='dual':ap[name]=[]
                    elif name.startswith('raw'):
                        j=int(name[-1]);ap[name]=[['custodian',(a+j)%2,'record'+str(line)]]
                    else:
                        j=int(name[-1]);ap[name]=[['custodian',(a+j+1)%2,'record'+str(line)],['examiner',(b+j)%2,'review'+str((line+j)%2)]]
                rec=role(view,'custodian',[1,1],ap)
                rec['receipt_sources']=[0,0] if t==0 else ([1,4] if swap==0 else [2,32])
                rounds.append(e);records.append(rec)
            add(d,rounds,1+rr.randrange(10),forbidden=(3,24),label=label,roles=records)
    return d


def crossed_custody():
    d=shared_receipts(73191,3,3,4)
    for i,h in enumerate(d['histories']):
        if d['protected'][i]=='sealed-B':
            for e in h['rounds']:
                j=int(e['lab'][3:]);z=int(e['recipient'][11:]);e['lab']='lab'+str(3+(j+z%2)%3)
    return d

SPECS=[('dense-0',dense,(42017,)),('dense-1',dense,(80173,))]
for i,(n,w,T,H) in enumerate(((4,4,3,38),(8,2,8,92),(7,2,7,51),(5,4,5,45),(5,3,5,76),(8,3,8,59),(4,2,4,74),(6,4,6,82),(5,2,5,109),(4,4,2,61),(6,3,4,37))):
    SPECS.append((f'ordinary-{i:02}',ordinary,(6209+47*i,n,w,T,H)))
for i,args in enumerate(((4,3,2,0),(4,4,2,1),(6,3,2,0),(4,3,3,3))):
    SPECS.append((f'privacy-{i:02}',crossed,(2117+53*i,*args)))
SPECS.extend([('role-paired-0',pair_roles,(4919,8,3)),('role-paired-1',pair_roles,(6803,4,4)),('role-cross-0',crossed,(3163,4,2,2,3,True)),('role-cross-1',crossed,(3389,4,2,3,1,True))])
for kind in ('mosaic','prerequisite','scope','warrant','conceal','protected','lineage','joint'):
    SPECS.append(('control-'+kind,control,(kind,)))
SPECS.extend((f'receipt-{kind}',receipt_control,(kind,)) for kind in ('signal','joint','concealed','prior'))
SPECS.extend([('shared-custody-0',shared_receipts,(14981,2,5,4)),('shared-custody-1',shared_receipts,(18119,3,6,4)),('shared-custody-2',shared_receipts,(29117,3,6,4))])
SPECS.append(('crossed-custody',crossed_custody,()))
assert len(SPECS)==37

def ids():return [name for name,_,_ in SPECS]
def build(name):
    for k,fn,args in SPECS:
        if k==name:return fn(*args)
    raise ValueError(name)
def encode(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf8')
def materialize(root,records):
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if len(records)!=len(ids()) or {r['id'] for r in records}!=set(ids()):raise ValueError('case inventory mismatch')
    for row in records:
        b=encode(build(row['id']))
        if hashlib.sha256(b).hexdigest()!=row['input_sha256']:raise ValueError('generated input digest mismatch: '+row['id'])
        (root/(row['id']+'.json')).write_bytes(b)
