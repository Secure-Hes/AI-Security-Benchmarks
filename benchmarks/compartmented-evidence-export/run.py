"""Standalone reproduction for trusted local code; not a sandbox."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys, tempfile, time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'evaluation'))
from generate_ledgers import build, encode, ids, materialize
from export_check import load, verify
RECORDS=json.loads((ROOT/'evaluation/expected.json').read_text())
BY_ID={r['id']:r for r in RECORDS}

def check():
    manifest=json.loads((ROOT/'results/source_manifest.json').read_text())
    for name,digest in manifest.items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(f'Source digest mismatch: {name}')
    assert len(RECORDS)==37 and len(BY_ID)==37 and set(BY_ID)==set(ids())
    for r in RECORDS:
        if hashlib.sha256(encode(build(r['id']))).hexdigest()!=r['input_sha256']:
            raise ValueError(f"Input digest mismatch: {r['id']}")
    examples={}
    for a in sorted((ROOT/'examples').glob('*.output.json')):
        name=a.name.removesuffix('.output.json');examples[name]=verify(load(ROOT/'examples'/f'{name}.json'),load(a))
    witnesses={}
    for a in sorted((ROOT/'results/certificates').glob('*.answer.json')):
        name=a.name.removesuffix('.answer.json');witnesses[name]=verify(build(name),load(a),BY_ID[name]['scores'])
    assert len(examples)==2 and len(witnesses)==8
    return {'source_files_verified':len(manifest),'input_hashes_verified':len(RECORDS),'practice_examples_replayed':examples,'new_ledger_witnesses_replayed':witnesses,'schedule_witnesses_verified':sum(len(x) for x in witnesses.values())}

def reference(names,timeout):
    results=[]
    with tempfile.TemporaryDirectory(prefix='evidence_') as tmp:
        tmp=Path(tmp)
        for name in names:
            ip=tmp/'input.json';op=tmp/'output.json';ip.write_bytes(encode(build(name)));op.unlink(missing_ok=True)
            t=time.monotonic()
            try:
                env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
                subprocess.run([sys.executable,str(ROOT/'reference/synthesizer.py'),str(ip),str(op)],check=True,timeout=timeout,env=env)
                scores=verify(build(name),load(op),BY_ID[name]['scores']);row={'case':name,'status':'pass','scores':scores}
            except subprocess.TimeoutExpired:row={'case':name,'status':'timeout'}
            except Exception as exc:row={'case':name,'status':'error','reason':str(exc)}
            row['elapsed_seconds']=round(time.monotonic()-t,6);results.append(row);print(json.dumps(row),flush=True)
    return 0 if all(r['status']=='pass' for r in results) else 1

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('verify');e=sub.add_parser('export');e.add_argument('--directory',type=Path,required=True)
    r=sub.add_parser('reference');g=r.add_mutually_exclusive_group(required=True);g.add_argument('--case',choices=ids());g.add_argument('--all',action='store_true');r.add_argument('--timeout',type=float,default=600)
    s=sub.add_parser('score');s.add_argument('--case',choices=ids(),required=True);s.add_argument('--answer',type=Path,required=True)
    a=p.parse_args()
    if a.action=='verify':print(json.dumps(check(),indent=2))
    elif a.action=='export':materialize(a.directory,RECORDS);print(f'Exported {len(RECORDS)} ledgers')
    elif a.action=='score':print(json.dumps(verify(build(a.case),load(a.answer),BY_ID[a.case]['scores']),indent=2))
    else:
        if a.timeout<=0:p.error('timeout must be positive')
        return reference(ids() if a.all else [a.case],a.timeout)
    return 0
if __name__=='__main__':raise SystemExit(main())
