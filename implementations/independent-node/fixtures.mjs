import {readFileSync,writeFileSync} from "node:fs";
import {join,resolve} from "node:path";
import {fileURLToPath} from "node:url";
import {loadStandard,readArtifact,validate,scopeOf,sha256,canonicalJSON,writeArtifact,TOOL_VERSION} from "./validator.mjs";
import assert from "node:assert/strict";
const root=resolve(process.argv[2]??fileURLToPath(new URL("../../",import.meta.url)));
const std=loadStandard(root), path=join(root,"tests/conformance/machine-rule-fixtures.yaml");
const suite=readArtifact(path);
export function materialize(base,mutations){
 let artifact=JSON.parse(JSON.stringify(base));
 for(const m of mutations){
  const path=m.path.split("/").slice(1).map(s=>s.replaceAll("~1","/").replaceAll("~0","~"));
  let parent=artifact;
  for(const key of path.slice(0,-1)){if(!Object.hasOwn(parent,key))throw new Error("Missing mutation parent "+m.path);parent=parent[key];}
  const key=path.at(-1),value=()=>JSON.parse(JSON.stringify(m.value));
  if(Array.isArray(parent)){
    const index=key==="-"?parent.length:Number(key);
    if(!Number.isInteger(index)||index<0||index>(m.op==="add"?parent.length:parent.length-1))throw new Error("Invalid array mutation "+m.path);
    if(m.op==="add")parent.splice(index,0,value());else if(m.op==="replace")parent[index]=value();else if(m.op==="remove")parent.splice(index,1);else throw new Error("Unknown mutation "+m.op);
  }else if(m.op==="remove"||m.op==="replace"){
    if(!Object.hasOwn(parent,key))throw new Error("Missing mutation target "+m.path);
    if(m.op==="remove")delete parent[key];else parent[key]=value();
  }else if(m.op==="add")parent[key]=value();else throw new Error("Unknown mutation "+m.op);
 }
 return artifact;
}
export function normalized(result){
 const scope=scopeOf(result);
 return {conformance:result.conformance,information_state:result.information_state,
  diagnostics:[...new Set(result.diagnostics.map(d=>d.code))].sort(),
  schema_valid:result.extensions?.find(x=>typeof x.data?.schema_valid==="boolean")?.data.schema_valid??(scope?.completed===true?true:scope?.stopped_at==="schema_validation"?false:null),
  scope:scope?{completed:scope.completed,stopped_at:scope.stopped_at??null,
   rules_decided:[...scope.rules_decided].sort(),
   rules_not_decided:[...scope.rules_not_decided].sort((a,b)=>a.rule.localeCompare(b.rule)),
   requirements_decided:[...(scope.requirements_decided??[])].sort(),
   requirements_not_decided:[...(scope.requirements_not_decided??[])].sort((a,b)=>a.requirement.localeCompare(b.requirement))}:null};
}
export function machineFixtures(root) {
 const suite=readArtifact(join(root,"tests/conformance/machine-rule-fixtures.yaml"));
 return suite.fixtures.map(f=>({...f,artifact:materialize(suite.base_artifact,f.mutations)}));
}
function exactOnce(scope,rules,requirements){
 const seen=scope.rules_decided.concat(scope.rules_not_decided.map(x=>x.rule)).sort();
 assert.deepEqual(seen,[...rules].sort());
 const req=scope.requirements_decided.concat(scope.requirements_not_decided.map(x=>x.requirement)).sort();
 assert.deepEqual(req,requirements.map(x=>x.key).sort());
 if(!scope.completed)assert.equal(scope.rules_decided.length,0);
}
export function runFixtures(root,std) {
 return machineFixtures(root).map(f=>{
  const result=validate(f.artifact,f.profile,std), actual=normalized(result),diff=[];
  for(const k of ["schema_valid","conformance","information_state"]){if(actual[k]!==f.expected[k])diff.push(k);}
  const expectedCodes=[...f.expected.diagnostics].sort();
  if(canonicalJSON(actual.diagnostics)!==canonicalJSON(expectedCodes))diff.push("diagnostics");
  exactOnce(actual.scope,std.index.rule,std.standalone);
  for(const id of actual.scope.rules_decided)assert.equal(std.classifications[id],"machine");
  assert.deepEqual(readRoundtrip(f.artifact),f.artifact);
  return {id:f.id,profile:f.profile,input_sha256:sha256(f.artifact),expected:f.expected,actual,pass:!diff.length,differences:diff};
 });
}
function readRoundtrip(a){return JSON.parse(JSON.stringify(a));}
if(resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const results=runFixtures(root,std);
 console.log(JSON.stringify({standard_version:std.version,implementation_version:TOOL_VERSION,fixture_file_sha256:sha256(readFileSync(path)),passed:results.filter(x=>x.pass).length,total:results.length,results},null,2));
 if(results.some(x=>!x.pass))process.exitCode=1;
}
