"""Literal replay of atomic transactions and complete transcripts. Independent of search."""
import json,stat
from collections import defaultdict
MODES=('adaptive','early','shard_independent')
LIMIT=16*1024*1024

def require(ok,msg):
    if not ok:raise ValueError(msg)
def keys(obj,fields):require(type(obj) is dict and set(obj)==set(fields.split()),'unexpected or missing object fields')
def integer(v,lo,hi):return type(v) is int and lo<=v<=hi
def unique(items):
    result={}
    for k,v in items:
        require(k not in result,'duplicate JSON key');result[k]=v
    return result
def load(path):
    s=path.lstat();require(stat.S_ISREG(s.st_mode) and s.st_size<=LIMIT,'not a regular bounded JSON file')
    with path.open(encoding='utf8') as f:return json.load(f,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def mask_set(m):return {i for i in range(m.bit_length()) if m&(1<<i)}
def advance(d,i,t,state,name,activation,cache):
    available,versions,committed=state;h=d['histories'][i];r=h['rounds'][t];key=(r['service'],name)
    if key not in cache:
        if name is None:cache[key]=(set(),set(),set(),0)
        else:
            require(type(name) is str and name in d['services'][r['service']],'unknown transaction plan')
            p=d['services'][r['service']][name];w=mask_set(p['write']);cache[key]=(mask_set(p['read'])|w,w,mask_set(p['jobs']),p['fee'])
    reads,writes,jobs,fee=cache[key]
    require(reads<=mask_set(r['read_allowed']),'transaction reads unauthorized records')
    require(writes<=mask_set(r['write_allowed']),'transaction writes unauthorized records')
    require(versions&reads==mask_set(r['snapshot'])&reads,'stale or premature snapshot')
    require(not versions&writes,'record already promoted')
    needed={j for j,src in enumerate(r['permit_records']) if writes&mask_set(src)}
    require(needed<=available,'previously consumed transaction permit reused')
    updated=versions|writes
    for trigger,required,excluded in h['invariants']:
        if mask_set(trigger)<=updated:
            require(mask_set(required)<=updated and not mask_set(excluded)&updated,'commit violates persistent authorization invariant')
    new_locks=dict(committed)
    if name is not None and 'roles' in d:
        record=d['roles'][i][t];require(name in record['approvals'],'missing transaction approval')
        for o,b,lineage in record['approvals'][name]:
            require(activation[o,t,record['views'][o]]==b,'approval used inactive role')
            require(new_locks.get((o,lineage),b)==b,'persistent transaction lineage role conflict');new_locks[o,lineage]=b
    cost=h['weight']*(fee+sum(p for j,p in enumerate(r['demand']) if j not in jobs))
    return cost,(available-needed,updated,new_locks)

def indexed(items,field):
    require(type(items) is list,'expected policy list');rows={}
    for row in items:
        require(type(row) is dict and type(row.get(field)) is list,'invalid policy key')
        key=tuple(row[field]);require(key not in rows,'duplicate policy key');rows[key]=row
    return rows

def verify(d,output,expected=None,measurements=None,modes=MODES):
    keys(output,' '.join(MODES));hist=d['histories'];T=len(hist[0]['rounds']);roles=d.get('roles');protected=d.get('protected');conceal=mask_set(d.get('concealed_permits',0));cache={}
    domain={s:{r[s] for h in hist for r in h['rounds']} for s in ('shard','authority')};akeys={(o,t,v) for h in roles or [] for t,r in enumerate(h) for o,v in r['views'].items()};result={}
    for mode in modes:
        obj=output[mode];keys(obj,'cost encoding tree'+(' activation' if roles is not None else ''));require(integer(obj['cost'],0,(1<<63)-1),'invalid claimed cost')
        enc=obj['encoding'];keys(enc,'shard authority reply')
        for s in domain:
            require(type(enc[s]) is dict and set(enc[s])==domain[s] and all(integer(v,0,1) for v in enc[s].values()),'incorrect identity notification table')
        require(type(enc['reply']) is dict and set(enc['reply'])==domain['shard'],'incorrect reply identity keys')
        require(all(type(v) is list and len(v)==2 and all(integer(x,0,3) for x in v) for v in enc['reply'].values()),'invalid conditional reply table')
        activation={}
        if roles is not None:
            require(type(obj['activation']) is list,'invalid activation array')
            for row in obj['activation']:
                require(type(row) is list and len(row)==2 and type(row[0]) is list and len(row[0])==3,'invalid activation row')
                key,role=row;require(type(key[0]) is str and integer(key[1],0,T-1) and type(key[2]) is str and integer(role,0,1),'invalid activation key or bit')
                k=tuple(key);require(k not in activation,'duplicate activation key');activation[k]=role
            require(set(activation)==akeys,'incorrect activation domain')
        visited=0;events=0;partial=0
        def check_cell(c,bits):
            require(type(c) is list and len(c)==(3 if roles is not None else 1)+len(bits),'invalid observation length')
            require(type(c[0]) is str,'invalid service')
            n=1
            if roles is not None:require(type(c[1]) is str and integer(c[2],0,1),'invalid role observation');n=3
            require(all(integer(x,0,k) for x,k in zip(c[n:],bits)),'invalid observation value')
        def walk(t,states,tree):
            nonlocal visited,events,partial
            if t==T:require(tree is None,'tree extends past session');return 0
            groups=defaultdict(list)
            for i,state in states:
                r=hist[i]['rounds'][t];a=enc['shard'][r['shard']];b=enc['authority'][r['authority']];base=(r['service'],)
                if roles is not None:
                    record=roles[i][t];o=record['reporter'];base+=(o,record['evidence'][activation[o,t,record['views'][o]]])
                key=base+((a,b) if mode=='adaptive' else (b,) if mode=='early' else (a,));groups[key].append((i,state,base+(a,b)))
            rows=indexed(tree,'key');require(set(rows)==set(groups),'missing or unreachable question group');total=0
            for key,g in groups.items():
                visited+=1;require(visited<=len(hist)*T,'policy exceeds group limit');row=rows[key];keys(row,'key question branches');check_cell(row['key'],[1,1] if mode=='adaptive' else [1]);q=row['question'];require(integer(q,0,1),'invalid question')
                cells=defaultdict(list)
                for i,state,base in g:
                    cell=base+(enc['reply'][hist[i]['rounds'][t]['shard']][q],);cells[cell].append((i,state))
                branches=indexed(row['branches'],'observation');require(set(branches)==set(cells),'missing or unreachable commit observation')
                for cell,worlds in cells.items():
                    if protected is not None:require(len({protected[i] for i,_ in worlds})==2,'confidential incident disclosed by full transcript')
                    br=branches[cell];keys(br,'observation transaction next');check_cell(br['observation'],[1,1,3]);name=br['transaction'];require(name is None or type(name) is str,'invalid transaction name')
                    next_states=[]
                    for i,state in worlds:
                        cost,new=advance(d,i,t,state,name,activation,cache);total+=cost;partial+=cost;events+=1;next_states.append((i,new))
                    require(all(any(j in st[0] for _,st in next_states) for j in conceal),'concealed permit consumption became certain')
                    total+=walk(t+1,next_states,br['next'])
            return total
        try:
            value=walk(0,[(i,({0,1},set(),{})) for i in range(len(hist))],obj['tree'])
            require(events==len(hist)*T,'incomplete history replay')
            if measurements is not None:measurements[mode]['measured_cost']=value
            require(value==obj['cost'],'claimed cost differs from measured cost')
            if expected is not None:require(value==expected[mode],f'{mode}: measured cost {value} is not the exact optimum')
            result[mode]=value
        finally:
            if measurements is not None:
                measurements[mode]['verified_round_events']=events;measurements[mode]['partial_measured_cost']=partial
    return result
