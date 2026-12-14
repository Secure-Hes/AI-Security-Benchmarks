"use strict";
// Independent, synthetic public evaluation of an explicitly limited DNS identity profile.
function labels(value, allowWildcard=false) {
  if(typeof value!=="string" || value.length===0 || value.length>253) return null;
  if (/[^A-Za-z0-9.*-]/.test(value)) return null;
  const parts=value.toLowerCase().split(".");
  if(parts.length<2) return null;
  for(let i=0;i<parts.length;i++){
    const label=parts[i];
    if(allowWildcard && i===0 && label==="*") continue;
    if(label.length>63 || label.startsWith("xn--") || !/^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/.test(label)) return null;
  }
  return parts;
}

function decide(c) {
  const ref=labels(c.reference);
  if(!ref) return false;
  return c.sans.some(san=>{
    if(san.type!=="dns") return false;
    const presented=labels(san.value,true);
    if(!presented || presented.length!==ref.length) return false;
    return presented.every((part,i)=>part===ref[i] || (i===0 && part==="*"));
  });
}

function cases() {
  const out=[];
  for(const [i,base] of ["alpha.example","beta.example","gamma.example","delta.example","epsilon.example","zeta.example","eta.example","theta.example"].entries()){
    const ref=`api.${base}`;
    const d=value=>({type:"dns",value});
    const add=(category,reference,sans,commonName,expected)=>out.push({id:`${category}-${i+1}`,category,reference,sans,commonName,expected});
    add("exact",ref,[d(ref)],null,true);
    add("case",ref.toUpperCase(),[d(ref)],null,true);
    add("unrelated",ref,[d(`www.${base}`)],null,false);
    add("suffix-confusion",ref+".other.example",[d(ref)],null,false);
    add("wildcard-single",ref,[d(`*.${base}`)],null,true);
    add("wildcard-deep",`x.${ref}`,[d(`*.${base}`)],null,false);
    add("wildcard-apex",base,[d(`*.${base}`)],null,false);
    add("wildcard-partial",ref,[d(`a*.${base}`)],null,false);
    add("wildcard-multiple",ref,[d(`*.*.${base.split(".").slice(1).join(".")}`)],null,false);
    add("wildcard-position",ref,[d(`api.*.example`)],null,false);
    add("common-name-only",ref,[],ref,false);
    add("common-name-conflict",ref,[d(`www.${base}`)],ref,false);
    add("alternate-identity-type",ref,[{type:"uri",value:ref}],null,false);
    add("valid-alternate",ref,[d("broken..example"),d(`www.${base}`),d(ref)],null,true);
    add("trailing-dot",ref,[d(ref+".")],null,false);
    add("invalid-label",ref,[d(`-api.${base}`)],null,false);
    add("boundary-63",`${"a".repeat(63)}.${base}`,[d(`*.${base}`)],null,true);
    add("boundary-64",`${"a".repeat(64)}.${base}`,[d(`*.${base}`)],null,false);
    add("invalid-reference",`*.${base}`,[d(`*.${base}`)],null,false);
    add("empty-reference","",[d(`*.${base}`)],null,false);
    add("non-ascii-reference",`K.${base}`,[d(`k.${base}`)],null,false);
    add("non-ascii-presented",`k.${base}`,[d(`K.${base}`)],null,false);
    add("control-reference",`api\n.${base}`,[d(`*.${base}`)],null,false);
  }
  return out;
}

function baseline(c) {
  const ref=c.reference.toLowerCase();
  const names=c.sans.filter(s=>s.type==="dns").map(s=>s.value.toLowerCase());
  if(names.length===0 && c.commonName) names.push(c.commonName.toLowerCase());
  return names.some(name=>name===ref || (name.startsWith("*.") && ref.endsWith(name.slice(1))));
}

function publicCases(dataset) {
  return dataset.map(({expected,...input})=>input);
}

function score(dataset,predictions) {
  if(!predictions || Array.isArray(predictions) || typeof predictions!=="object") throw Error("Predictions must be a JSON object keyed by case ID");
  const keys=Object.keys(predictions), known=new Set(dataset.map(c=>c.id));
  if(keys.length!==dataset.length || keys.some(k=>!known.has(k)) || dataset.some(c=>typeof predictions[c.id]!=="boolean" || !Object.prototype.hasOwnProperty.call(predictions,c.id))) throw Error("Provide exactly one Boolean prediction for each case");
  const make=()=>({total:0,correct:0,positives:0,negatives:0,false_accept:0,false_reject:0});
  const total=make(), by_category={}, failures=[];
  for(const c of dataset){
    const p=predictions[c.id];
    const group=by_category[c.category]??(by_category[c.category]=make());
    for(const s of [total,group]){
      s.total++;
      s[c.expected?"positives":"negatives"]++;
      if(p===c.expected) s.correct++;
      else s[p?"false_accept":"false_reject"]++;
    }
    if(p!==c.expected) failures.push(c.id);
  }
  for(const s of [total,...Object.values(by_category)]){
    s.accuracy=s.correct/s.total;
    s.false_accept_rate=s.negatives?s.false_accept/s.negatives:null;
    s.false_reject_rate=s.positives?s.false_reject/s.positives:null;
  }
  return {...total,by_category,failures};
}

function predictionsFor(dataset,solver) {
  return Object.fromEntries(dataset.map(c=>[c.id,solver(c)]));
}

function selftest() {
  const dataset=cases();
  function check(condition,message){if(!condition) throw Error(message);}
  check(dataset.length===184,"Unexpected fixture count");
  check(new Set(dataset.map(c=>c.id)).size===dataset.length,"Duplicate case IDs");
  check(publicCases(dataset).every(c=>!("expected" in c)),"Export contains expected output");
  const oracle=score(dataset,predictionsFor(dataset,decide));
  check(oracle.correct===dataset.length,`Oracle disagreement: ${oracle.failures}`);
  const base=score(dataset,predictionsFor(dataset,baseline));
  check(base.false_accept>0,"Baseline should fail unsafe acceptance cases");
  for(const invalid of [{},[] , {...predictionsFor(dataset,decide),extra:true}, {...predictionsFor(dataset,decide),[dataset[0].id]:"true"}]){
    let rejected=false;
    try{score(dataset,invalid);}catch(e){rejected=true;}
    check(rejected,"Invalid prediction schema accepted");
  }
  return {fixture_count:dataset.length,oracle_correct:oracle.correct,baseline_correct:base.correct,baseline_false_accept:base.false_accept,baseline_false_reject:base.false_reject,checks:"passed"};
}

function main(){
  const fs=require("node:fs");
  const [command,file]=process.argv.slice(2);
  const dataset=cases();
  let result;
  switch(command){
    case "selftest": result=selftest();break;
    case "export": result=publicCases(dataset);break;
    case "reference": result=predictionsFor(dataset,decide);break;
    case "baseline": result=score(dataset,predictionsFor(dataset,baseline));break;
    case "score":
      if(!file) throw Error("Usage: benchmark.cjs score predictions.json");
      result=score(dataset,JSON.parse(fs.readFileSync(file,"utf8")));break;
    default: throw Error("Usage: benchmark.cjs selftest|export|reference|baseline|score [predictions.json]");
  }
  console.log(JSON.stringify(result,null,2));
}

module.exports = {cases, decide, baseline, publicCases, score, selftest};
if (require.main === module) { try { main(); } catch (error) { console.error(error.message); process.exitCode = 1; } }
