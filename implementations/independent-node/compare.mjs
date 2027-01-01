// Run only the reference implementation's documented CLI. Never import or parse its code.
import {spawnSync} from "node:child_process";
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {resolve,join} from "node:path";
import {fileURLToPath} from "node:url";
import {parse,stringify} from "yaml";
import {loadStandard,readArtifact,validate,decisionView,scopeOf,canonicalJSON,sha256,TOOL_VERSION} from "./validator.mjs";
import {machineFixtures,normalized} from "./fixtures.mjs";
import {strict as assert} from "node:assert";
import {compareDiagnosticContracts} from "./diagnostic-contract.mjs";

const root=resolve(process.argv[2]??fileURLToPath(new URL("../../",import.meta.url)));
const std=loadStandard(root);
const python=process.env.PYTHON??"python3";
const sourceCommit=spawnSync("git",["rev-parse","HEAD"],{cwd:root,encoding:"utf8"}).stdout?.trim()||null;
const directory=mkdtempSync(join(tmpdir(),"eai-independent-exchange-"));
const report={standard_version:std.version,implementation_version:TOOL_VERSION,source_commit:sourceCommit,
  clean_room:"Written from the canonical specification, schemas and published fixture descriptions without opening or importing the reference validator's source. Comparison calls only the published CLI.",
  trial_limit:"Internal engineering comparison with a separately authored Node implementation; not independent institutional adoption, not legal or educational certification.",
  tests:[],exchanges:[]};
function reference(file,profile){
 const r=spawnSync(python,[join(root,"implementations/reference-validator/eai_validator.py"),file,"--profile",profile],{cwd:root,encoding:"utf8",timeout:120000,maxBuffer:8*1024*1024});
 if(r.error)throw r.error;
 if(![0,1,2].includes(r.status))throw new Error("Reference CLI failed: "+r.status+" "+r.stderr);
 try{return {result:JSON.parse(r.stdout),exit:r.status};}
 catch{throw new Error("Reference CLI did not return JSON: "+r.stderr+" "+r.stdout.slice(0,200));}
}
function nameMeaning(a){
 return {goal:a.goal,actors:a.actors,process_positions:a.process_positions,claim_type:a.claim_type,evidence_items:a.evidence_items,unknowns:a.unknowns};
}
function compare(id,artifact,profile,trial=false){
 const name=join(directory,id+".json");
 writeFileSync(name,JSON.stringify(artifact));
 const restored=readArtifact(name), roundTrip=parse(stringify(restored));
 assert.equal(canonicalJSON(roundTrip),canonicalJSON(artifact),"Input exchange must retain all represented meaning");
 const own=validate(restored,profile,std),other=reference(name,profile);
 // Import the reference result into the independent consumer; preserve the complete envelope.
 const incoming=JSON.parse(JSON.stringify(other.result));
 const validates=std.schema("conformance-result")(incoming), ownValidates=std.schema("conformance-result")(own);
 const diagnosticContract=compareDiagnosticContracts(own,incoming,std.codebook,profile);
 const roundResult=parse(stringify(incoming));
 assert.equal(canonicalJSON(roundResult),canonicalJSON(other.result),"Result exchange must retain all represented meaning");
 const x=normalized(own),y=normalized(incoming),differences=[];
 for(const k of ["conformance","information_state","diagnostics","schema_valid","scope"]){
  if(k==="schema_valid" && y[k]===null){differences.push({field:k,independent:x[k],reference:y[k],kind:"reference_not_exposed"});continue;}
  if(canonicalJSON(x[k])!==canonicalJSON(y[k])){
    const d={field:k,independent:x[k],reference:y[k]};
    // The conformance-suite explicitly allows an informational EAI-D015 for unmapped source elements.
    // Keep the emitted finding in the report; compare its nonblocking meaning, not display parity.
    if(k==="diagnostics"){
      const delta=[...new Set([...x[k].filter(code=>!y[k].includes(code)),...y[k].filter(code=>!x[k].includes(code))])];
      if(delta.length&&delta.every(code=>code==="EAI-D015"&&std.codebook.get(code)?.effect==="none"&&std.codebook.get(code)?.severity==="info"))
        d.kind="permitted_optional_information";
    }
    differences.push(d);
  }
 }
 const result={id,profile,source_commit:sourceCommit,input_sha256:sha256(artifact),input_file_sha256:sha256(readFileSync(name)),
  input_exchange_lossless:true,result_exchange_lossless:true,reference_result_schema_valid:validates,independent_result_schema_valid:ownValidates,diagnostic_contract:diagnosticContract,
  reference_cli_exit:other.exit,independent:x,reference:y,differences,
  independent_view:decisionView(own),reference_view:decisionView(incoming)};
 if(trial){
   // A real interchange is tested through both CLIs, including the independent tool's YAML export.
   // The reference CLI is a validator, not an artifact exporter; do not claim that it exported input.
   const yamlName=join(directory,id+".yaml"),yamlText=stringify(roundTrip);
   writeFileSync(yamlName,yamlText);
   const fromYAML=readArtifact(yamlName),ownYAML=validate(fromYAML,profile,std),refYAML=reference(yamlName,profile);
   result.meaning_retained={...nameMeaning(roundTrip),all_input_fields_equal:true};
   result.exchange={
      input:artifact,independent_result:own,reference_result:incoming,
      independent_yaml_export_sha256:sha256(readFileSync(yamlName)),
      imported_reference_result_schema_valid:validates,
      original_and_yaml_meaning_equal:canonicalJSON(artifact)===canonicalJSON(fromYAML),
      independent_yaml_and_json_outcomes_equal:canonicalJSON(normalized(ownYAML))===canonicalJSON(x),
      reference_yaml_and_json_outcomes_equal:canonicalJSON(normalized(refYAML.result))===canonicalJSON(y),
      yaml_diagnostic_contract_compatible:compareDiagnosticContracts(ownYAML,refYAML.result,std.codebook,profile).compatible,
      reference_cli_does_not_export_artifact:true
   };
 }
 return result;
}
try{
 for(const fixture of machineFixtures(root))report.tests.push(compare(fixture.id,fixture.artifact,fixture.profile));
 // All listed worked conformance cases go through both tools. Human-review expectations
 // are documented in the source files, not converted into automatic verdicts.
 const examples=["argumentation","collaboration","creation","edi-2.0","instruction","knowledge-building","pedagogical","professional-reflection","protection","scaffolding","self-regulation"];
 for(const group of examples){
   const suite=readArtifact(join(root,"tests/conformance",group+"-cases.yaml"));
   for(const [i,row] of suite.cases.entries()){
     const artifact=readArtifact(resolve(root,"tests/conformance",row.case));
     const p=row.profile??(group==="protection"? (artifact.claim_type==="independent_mastery"?"CP-03":"CP-07") : "CP-03");
     report.tests.push({...compare("worked-"+group+"-"+i,artifact,p),expected_semantic_review:{conformance:row.expected_conformance,information_state:row.expected_information_state,diagnostics:row.expected_diagnostics},source_path:row.case});
   }
 }
 const adapter=readArtifact(join(root,"adapters/edi-2.0/adapter.yaml"));
 report.exchanges.push(compare("artifact-boundary",adapter,"CP-04",true));
 const base=readArtifact(join(root,"tests/conformance/machine-rule-fixtures.yaml")).base_artifact;
 const protection=JSON.parse(JSON.stringify(base));
 protection.actors[0].core_actions[0].protection={dimensions:[{requirement_id:"PRT-01",status:"delegable",bases:[]}]};
 report.exchanges.push(compare("profile-boundary-basic",protection,"CP-01",true));
 report.exchanges.push(compare("profile-boundary-protection",protection,"CP-07",true));
 report.exchanges.push(compare("review-boundary",readArtifact(join(root,"examples/protection/ai-product-mastery-invalid.yaml")),"CP-03",true));
 const lookup=(r,rule)=>r?.scope?.rules_decided.includes(rule)?"decided":r?.scope?.rules_not_decided.find(x=>x.rule===rule)?.reason??"not_reported";
 const [artifact,basic,protectedCase,review]=report.exchanges;
 report.trial_assertions={
   adapter_rule_027_not_decided:["not_applicable"].includes(lookup(artifact.independent,"EAI-R027"))&&["not_applicable"].includes(lookup(artifact.reference,"EAI-R027")),
   profile_01_does_not_close_029:lookup(basic.independent,"EAI-R029")!=="decided"&&lookup(basic.reference,"EAI-R029")!=="decided",
   profile_07_blocks_missing_delegable_basis:protectedCase.independent.conformance==="non_conformant"&&protectedCase.reference.conformance==="non_conformant",
   review_not_promoted_to_approval:review.independent_view.review_status==="not_fully_evaluated"&&review.reference_view.review_status==="not_fully_evaluated",
   review_boundary_automatic_pass:review.independent.conformance==="conformant"&&review.reference.conformance==="conformant",
   actual_yaml_json_interchange_stable:report.exchanges.every(row=>row.exchange.original_and_yaml_meaning_equal&&row.exchange.independent_yaml_and_json_outcomes_equal&&row.exchange.reference_yaml_and_json_outcomes_equal&&row.exchange.imported_reference_result_schema_valid&&row.exchange.yaml_diagnostic_contract_compatible)
 };
 report.agreement=report.tests.concat(report.exchanges).every(r=>r.reference_result_schema_valid&&r.independent_result_schema_valid&&r.diagnostic_contract.compatible&&r.differences.every(d=>["reference_not_exposed","permitted_optional_information"].includes(d.kind)))&&Object.values(report.trial_assertions).every(Boolean);
 console.log(JSON.stringify(report,null,2));
 if((process.env.EAI_REQUIRE_AGREEMENT==="1"||std.version==="0.6.0")&&!report.agreement)process.exitCode=1;
}catch(error){console.error(error.stack);process.exitCode=2;}
finally{rmSync(directory,{recursive:true,force:true});}
