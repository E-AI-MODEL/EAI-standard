import {readFileSync} from "node:fs";
const file=process.argv[2],r=JSON.parse(readFileSync(file,"utf8"));
if(r.results){
 console.log(JSON.stringify({version:r.standard_version,passed:r.passed,total:r.total,failed:r.results.filter(x=>!x.pass).map(x=>({id:x.id,differences:x.differences,expected:x.expected,actual:{schema_valid:x.actual.schema_valid,conformance:x.actual.conformance,information_state:x.actual.information_state,diagnostics:x.actual.diagnostics}}))},null,2));
}else{
 const scopeMap=s=>Object.fromEntries([...(s?.rules_decided??[]).map(id=>[id,"decided"]),...(s?.rules_not_decided??[]).map(x=>[x.rule,x.reason]),...(s?.requirements_decided??[]).map(id=>[id,"decided"]),...(s?.requirements_not_decided??[]).map(x=>[x.requirement,x.reason])]);
 const diffs=r.tests.concat(r.exchanges).filter(x=>x.differences.length).map(x=>({id:x.id,profile:x.profile,differences:x.differences.map(d=>{
  if(d.field!=="scope")return d;
  const a=scopeMap(d.independent),b=scopeMap(d.reference);
  return {...d,independent:undefined,reference:undefined,scope_differences:Object.keys({...a,...b}).filter(k=>a[k]!==b[k]).map(k=>[k,a[k]??null,b[k]??null]),independent_completed:d.independent?.completed,reference_completed:d.reference?.completed};
 })}));
 // Full per-case scope differences are retained in the artifact. Summaries show all outcome differences and
 // a compact rule comparison for the three explicit independent exchange trials.
 console.log(JSON.stringify({version:r.standard_version,source_commit:r.source_commit,agreement:r.agreement,trial_assertions:r.trial_assertions,tests:r.tests.length,exchanges:r.exchanges.length,
  differences:diffs.map(x=>({...x,differences:x.differences.map(d=>d.field==="scope"&&!["artifact-boundary","profile-boundary-basic","profile-boundary-protection","review-boundary"].includes(x.id)?{field:"scope",count:d.scope_differences.length}:d)}))},null,2));
}
