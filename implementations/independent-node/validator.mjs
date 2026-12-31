// Independent implementation based only on the EAI public contract, schemas and fixtures.
import Ajv2020 from "ajv/dist/2020.js";
import addFormats from "ajv-formats";
import {parse, stringify} from "yaml";
import {readFileSync, readdirSync, existsSync} from "node:fs";
import {join, resolve} from "node:path";
import {createHash} from "node:crypto";

export const TOOL_VERSION = "0.1.0";
export const SUPPORTED = new Set(["CP-01","CP-02","CP-03","CP-04","CP-07","CP-08"]);
const NS = "https://e-ai-model.github.io/EAI-standard/implementations/independent-node/";
const list = x => Array.isArray(x) ? x : [];
const has = (x,k) => Object.hasOwn(x ?? {},k);
const clone = x => JSON.parse(JSON.stringify(x));
export const canonicalJSON = value => JSON.stringify(sort(value));
function sort(v) {
  if (Array.isArray(v)) return v.map(sort);
  return v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])) : v;
}
export const sha256 = value => createHash("sha256").update(typeof value==="string" || Buffer.isBuffer(value) ? value : canonicalJSON(value)).digest("hex");
export const readArtifact = filename => parse(readFileSync(filename,"utf8"), {uniqueKeys:true});
export const writeArtifact = value => stringify(value);
export const ptr = (base,key) => base + "/" + String(key).replaceAll("~","~0").replaceAll("/","~1");
const read = (root,p) => readArtifact(join(root,p));
const ids = xs => new Set(list(xs).map(x=>x.id));

export function loadStandard(root) {
  root=resolve(root);
  const manifest=read(root,"standard/public-interface.yaml");
  const version=manifest.standard_version;
  if (!["0.5.1-candidate","0.6.0"].includes(version)) throw new Error("Unimplemented standard version "+version);
  const contract=read(root,"standard/rule-executability.yaml");
  const profileSpec=read(root,"standard/conformance-profiles.yaml");
  const diagnostic=read(root,"standard/diagnostics.yaml");
  const ruleMap=read(root,"standard/rules.yaml");
  const identifierSpec=read(root,"standard/identifiers.yaml");
  const localMicrostructurePattern=identifierSpec.case_local_microstructure?.id_pattern??null;
  const files=manifest.canonical_artifacts.schemas.map(p=>resolve(root,"standard",p));
  // Registry schemas are supporting contracts in 0.5.1, rather than a second normative vocabulary.
  const ajv=new Ajv2020({strict:false,allErrors:true,validateFormats:true});
  addFormats(ajv);
  const schemaNames=new Map();
  let canonicalScope=false;
  for (const filename of files) {
    const schema=JSON.parse(readFileSync(filename,"utf8"));
    const filenameOnly=filename.split("/").at(-1);
    schemaNames.set(filenameOnly,schema.$id);
    if(filenameOnly==="conformance-result.schema.json")canonicalScope=!!schema.properties?.evaluation_scope;
    ajv.addSchema(schema);
  }
  const registry=read(root,"registries/index.yaml");
  const index={
    action:ids(read(root,"standard/ai-actions.yaml").ai_actions),
    evidence:ids(read(root,"standard/evidence-types.yaml").evidence_types),
    protection:ids(read(root,"standard/protection.yaml").requirements),
    position:ids(read(root,"standard/concept-positioning.yaml").positions),
    rule:ids(ruleMap.normative_rules), skill:new Set(), microstructure:new Set(), remediation:new Set()
  };
  for (const [section,key,field] of [
    ["skill_registries","skill","skills"],
    ["microstructure_registries","microstructure","microstructures"],
    ["remediation_registries","remediation","interventions"]
  ]) for (const source of list(registry[section])) {
    for (const id of ids(read(root,"registries/"+source.path)[field])) index[key].add(id);
  }
  const draft=contract.applicability&&profileSpec.profile_requirements_without_rule ? null : read(root,"proposals/0.6-evaluation-scope/applicability-draft.yaml");
  const applicability=contract.applicability ?? Object.fromEntries(draft.rules.map(r=>[r.id,r]));
  const standalone=profileSpec.profile_requirements_without_rule ?? draft.profile_requirements_without_rule;
  if (Object.keys(applicability).length!==index.rule.size || [...index.rule].some(id=>!applicability[id])) throw new Error("Incomplete applicability contract");
  return {root,version,index,canonicalScope,localMicrostructurePattern,classifications:contract.rules,applicability,standalone,
    profiles:new Map(profileSpec.profiles.map(p=>[p.id,p])),
    codebook:new Map(diagnostic.diagnostics.map(d=>[d.code,d])),
    schema(name){const id=schemaNames.get(name+".schema.json");if(!id)throw new Error("Schema not declared: "+name);return ajv.getSchema(id);}};
}
function caseActions(a){return list(a?.actors).flatMap(actor=>list(actor.core_actions));}
const protections = a => a?.dimensions ? [a] : caseActions(a).map(x=>x.protection).filter(x=>x!=null);
function artifactType(a,p) {
  if (p==="CP-04") return "adapter";
  if (p==="CP-07" && !has(a,"actors")) return "protection_assessment";
  return "case";
}
function profileClosure(p, std) {
  const found=new Set([p]);
  for (const key of list(std.profiles.get(p)?.requires)) {
    const m=/^all_(CP-\d\d)_requirements$/.exec(key);
    if(m) for (const inherited of profileClosure(m[1],std)) found.add(inherited);
  }
  return found;
}
const BASELINE_CONDITIONS={"EAI-R004":"decomposition_relevant","EAI-R007":"claim_present","EAI-R008":"independent_mastery_claim","EAI-R009":"human_control_or_professional_judgement","EAI-R010":"handback_claim","EAI-R011":"remediation_referenced_or_described","EAI-R013":"multiple_actors","EAI-R016":"implementation_declaration","EAI-R017":"independence_claim","EAI-R021":"extension_present","EAI-R025":"context_review","EAI-R026":"implementation_declaration","EAI-R028":"decomposed_action","EAI-R033":"concept_positions_present","EAI-R035":"context_review","EAI-R037":"context_review","EAI-R038":"context_review"};
function condition(code,a,t) {
  const claim=a.claim_type, actions=caseActions(a), decomposed=actions.some(x=>list(x.microstructures).length>0);
  switch(code){
    case undefined: return true;
    case "decomposition_relevant": return decomposed?true:null;
    case "claim_present": return claim==="none"?false:typeof claim==="string"?true:null;
    case "independent_mastery_claim": return claim==="independent_mastery";
    case "human_control_or_professional_judgement": return a.human_control!=null||claim==="professional_judgement";
    case "handback_claim": return ["none","current_performance"].includes(claim)?false:null;
    case "remediation_referenced_or_described": return actions.some(x=>list(x.microstructures).some(m=>m.remediation_ref!=null))?true:null;
    case "multiple_actors": return list(a.actors).length>1||list(a.actors).some(x=>x.actor==="multiple_humans");
    case "implementation_declaration": return t==="implementation";
    case "independence_claim": return ["independent_mastery","retention","transfer"].includes(claim)?true:claim==="none"?false:null;
    case "extension_present": return list(a.extensions).length>0;
    case "decomposed_action": return decomposed;
    case "concept_positions_present": return list(a.concept_meanings).some(x=>x.position_ref!=null)?true:list(a.concept_meanings).length?null:false;
    case "context_review": return null;
    default: return null; // No machine inference from a new, unimplemented applicability condition.
  }
}
function coverage(a,p,t,std,stopped) {
  const scope={completed:!stopped,stopped_at:stopped??null,rules_decided:[],rules_not_decided:[],requirements_decided:[],requirements_not_decided:[]};
  const types=new Set([t]);if(t==="case"&&protections(a).length)types.add("protection_assessment");
  const relevant=profileClosure(p,std);
  for(const id of [...std.index.rule].sort()){
    const item=std.applicability[id], cls=std.classifications[id];
    let reason;
    if(stopped) reason="evaluation_stopped";
    else if(!item.applies_to.some(x=>types.has(x))) reason="not_applicable";
    else {
      const applies=condition(item.condition??(!std.canonicalScope?BASELINE_CONDITIONS[id]:undefined),a,t);
      if(applies===false) reason="not_applicable";
      else if(item.profile_checks.length&&!item.profile_checks.some(k=>relevant.has(k.split(":")[0]))) reason="not_required_by_profile";
      else if(applies===null) reason="applicability_undetermined";
      else if(cls==="hybrid") reason="hybrid_judgement_not_supplied";
      else if(cls==="human_review") reason="human_review_not_supplied";
      else if(cls!=="machine") reason="not_supported";
    }
    if(reason)scope.rules_not_decided.push({rule:id,reason});
    else scope.rules_decided.push(id);
  }
  for(const item of std.standalone) {
    const reason=stopped?"evaluation_stopped":!item.applies_to.some(x=>types.has(x))?"not_applicable":
      !relevant.has(item.key.split(":")[0])?"not_required_by_profile":"not_supported";
    scope.requirements_not_decided.push({requirement:item.key,reason});
  }
  return scope;
}
export function validate(a,p,std) {
  if(!SUPPORTED.has(p))throw new Error("Unsupported profile: "+p);
  const t=artifactType(a,p), schemaName=t==="protection_assessment"?"protection-assessment":t;
  const diagnostics=[], unknown=[], optionalUnresolved=[], missing=new Set();
  const report=(code,path,details)=>{
    const d=std.codebook.get(code);
    if(!d && code!=="schema_invalid" && code!=="unsupported_version")throw new Error("Unknown diagnostic "+code);
    const entry=d ? {code,severity:d.severity,effect:d.effect,message:d.message,...(d.related_rule?{related_rule:d.related_rule}:{})}:
      {code:NS+code,severity:"error",effect:"non_conformance",message:code==="schema_invalid"?"Artifact does not satisfy its selected JSON Schema.":"Artifact version is not implemented."};
    diagnostics.push({...entry,path,...(details?{details}:{})});
  };
  const keep=(path,value)=>{if(!unknown.some(x=>x.path===path))unknown.push({path,value:clone(value)});};
  const incomplete=(path)=>missing.add(path);
  const idCheck=(kind,value,path)=>{if(value!=null&&!std.index[kind].has(value))report("EAI-D026",path,{identifier:value,identifier_class:kind});};
  let stopped=null, structuralValid=false;
  if((has(a,"standard_version") && a.standard_version!==std.version) || (!has(a,"standard_version") && t!=="protection_assessment")){
    stopped="standard_version";
    report(std.codebook.has("EAI-D034")?"EAI-D034":"unsupported_version","/standard_version",{declared_version:a?.standard_version??null,supported:std.version});
    incomplete("/standard_version");
  } else {
    const checker=std.schema(schemaName);
    structuralValid=checker(a);
    if(!structuralValid){
      stopped="schema_validation";
      const codebook=new Map();
      for(const err of checker.errors){
        if(err.keyword==="if")continue; // parent wrapper repeats child error
        let path=err.instancePath;
        if(err.keyword==="required")path=ptr(path,err.params.missingProperty);
        if(err.keyword==="additionalProperties")path=ptr(path,err.params.additionalProperty);
        let code=null;
        if(path==="/process_positions" || path.startsWith("/process_positions/")){code="EAI-D002";incomplete(path);}
        else if(path==="/goal"){code="EAI-D001";incomplete(path);}
        else if(path==="/context"||path==="/actors"||/\/process_position_refs(?:\/|$)/.test(path)){code="EAI-D021";incomplete(path);}
        else if(path==="/microstructures")code="EAI-D022";
        else if(/\/protection(?:\/|$)/.test(path)||t==="protection_assessment"&&(path==="/dimensions"||path.startsWith("/dimensions/")))code="EAI-D023";
        else if(/\/namespace$/.test(path))code="EAI-D018";
        else if(/\/action_kind$/.test(path))code="EAI-D029";
        else if(/\/(?:ai_actions|skill_refs|position_ref|evidence_type|remediation_ref)(?:\/|$)/.test(path))code="EAI-D026";
        else if(err.keyword!=="oneOf")code=std.codebook.has("EAI-D034")?"EAI-D034":"schema_invalid";
        if(code&&!codebook.has(code))codebook.set(code,path||"/");
      }
      if(!codebook.size)codebook.set(std.codebook.has("EAI-D034")?"EAI-D034":"schema_invalid","/");
      for(const [code,path] of codebook) report(code,path);
    }
  }
  const closure=profileClosure(p,std);
  function checkProtection(prot,at) {
    const seen=new Set();
    list(prot.dimensions).forEach((d,i)=>{
      const path=ptr(ptr(at,"dimensions"),i);
      idCheck("protection",d.requirement_id,ptr(path,"requirement_id"));
      if(seen.has(d.requirement_id))report("EAI-D023",path,{duplicate_dimension:d.requirement_id});
      seen.add(d.requirement_id);
      const bases=list(d.bases);
      if(["required","strongly_recommended","recommended"].includes(d.status)&&!bases.length)
        report("EAI-D023",path,{reason:"Typed basis required"});
      // CP-07 alone adds the rationale-or-basis condition for delegable status.
      if(p==="CP-07"&&d.status==="delegable"&&!bases.length&&!(typeof d.rationale==="string"&&d.rationale.trim()))
        report("EAI-D023",path,{reason:"CP-07 requires an explicit scoped rationale or basis"});
      if(p==="CP-07"&&d.status==="required"&&bases.length&&!bases.some(b=>b.applicability==="applicable"&&["eai_normative","legally_binding","locally_binding"].includes(b.bindingness)))
        report("EAI-D024",path,{reason:"No represented applicable binding basis"});
      if(d.status==="unknown")keep(ptr(path,"status"),d.status);
      bases.forEach((b,j)=>{
        const bp=ptr(ptr(path,"bases"),j);
        if(b.type==="eai_normative_rule")idCheck("rule",b.reference,ptr(bp,"reference"));
        // A contradictory serialized type/bindingness needs no interpretation of the underlying source.
        if(b.type==="scientific_evidence"&&b.bindingness==="legally_binding")report("EAI-D024",bp,{reason:"Recorded scientific evidence cannot itself be law"});
        for(const k of ["applicability","bindingness"])if(b[k]==="unknown")keep(ptr(bp,k),b[k]);
      });
    });
    list(prot.unknowns).forEach((v,i)=>keep(ptr(ptr(at,"unknowns"),i),v));
  }
  if(structuralValid) {
    if(t==="case"){
      const positions=ids(a.process_positions), evidence=ids(a.evidence_items);
      if(positions.size!==a.process_positions.length){report("EAI-D021","/process_positions",{reason:"Duplicate local position ID"});incomplete("/process_positions");}
      if(a.primary_process_position!=null&&!positions.has(a.primary_process_position)){report("EAI-D021","/primary_process_position");incomplete("/primary_process_position");}
      if(evidence.size!==list(a.evidence_items).length)report("EAI-D026","/evidence_items",{reason:"Duplicate local evidence ID"});
      list(a.evidence_items).forEach((e,i)=>{
        const path="/evidence_items/"+i;idCheck("evidence",e.evidence_type,path+"/evidence_type");
        for(const k of ["source_actor","independence"])if(e[k]==="unknown")keep(path+"/"+k,e[k]);
      });
      const actionIds=new Set();
      a.actors.forEach((actor,i)=>actor.core_actions.forEach((act,j)=>{
        const path="/actors/"+i+"/core_actions/"+j;
        if(actionIds.has(act.id))report("EAI-D021",path,{reason:"Duplicate core-action ID"});
        actionIds.add(act.id);
        list(act.process_position_refs).forEach((ref,k)=>{if(!positions.has(ref)){report("EAI-D021",path+"/process_position_refs/"+k,{reference:ref});incomplete(path+"/process_position_refs/"+k);}});
        list(act.skill_refs).forEach((ref,k)=>idCheck("skill",ref,path+"/skill_refs/"+k));
        if(act.status==="unknown")keep(path+"/status",act.status);
        if(has(act,"action_kind")&&act.action_kind===null)keep(path+"/action_kind",null);
        const ms=list(act.microstructures), memberIds=new Set();
        if(closure.has("CP-02")&&!ms.length){
          const state=act.decomposition?.status;
          if(state==="unknown"||state==="not_assessed")keep(path+"/decomposition",act.decomposition);
          else if(state!=="not_needed")incomplete(path+"/microstructures");
        }
        if(act.decomposition && ["unknown","not_assessed"].includes(act.decomposition.status))keep(path+"/decomposition",act.decomposition);
        ms.forEach((m,k)=>{
          const mp=path+"/microstructures/"+k;
          const local=std.localMicrostructurePattern && new RegExp(std.localMicrostructurePattern).test(m.id);
          if(!local)idCheck("microstructure",m.id,mp+"/id");
          if(memberIds.has(m.id))report("EAI-D026",mp+"/id",{reason:"Duplicate within core action"});memberIds.add(m.id);
          list(m.ai_actions).forEach((r,l)=>idCheck("action",r,mp+"/ai_actions/"+l));
          list(m.evidence_refs).forEach((r,l)=>{if(!evidence.has(r))report("EAI-D026",mp+"/evidence_refs/"+l,{reason:"Unresolved local evidence reference",reference:r});});
          idCheck("remediation",m.remediation_ref,mp+"/remediation_ref");
          if(m.human_execution==="unknown")keep(mp+"/human_execution",m.human_execution);
        });
        if(act.protection!=null)checkProtection(act.protection,path+"/protection");
      }));
      list(a.concept_meanings).forEach((m,i)=>{
        const path="/concept_meanings/"+i;
        idCheck("position",m.position_ref,path+"/position_ref");
        for(const k of ["meaning","position_ref"])if(m[k]===null)keep(path+"/"+k,null);
      });
      if(a.human_control&&Object.keys(a.human_control).length===0)keep("/human_control",{});
      if(a.human_control){
        for(const k of Object.keys(a.human_control)){
          if(a.human_control[k]==="unknown")keep("/human_control/"+k,a.human_control[k]);
          else if(a.human_control[k]===null&&k.startsWith("can_"))optionalUnresolved.push({path:"/human_control/"+k,value:null});
        }
        list(a.human_control.evidence_refs).forEach((ref,i)=>{if(!evidence.has(ref))report("EAI-D026","/human_control/evidence_refs/"+i,{reason:"Unresolved local evidence reference",reference:ref});});
      }
      if(p==="CP-07"&&!protections(a).length)incomplete("/actors");
      if(p==="CP-03"&&a.claim_type!=="none"&&!list(a.evidence_items).length&&!list(a.unknowns).length)incomplete("/evidence_items");
    } else if(t==="protection_assessment"){
      checkProtection(a,"");
    } else if(t==="adapter"){
      const source=ids(a.source_elements),mapped=new Set(),unmapped=new Set(list(a.unmapped_source_elements));
      if(source.size!==a.source_elements.length)report("EAI-D026","/source_elements",{reason:"Duplicate source identifier"});
      list(a.source_elements).forEach((e,i)=>list(e.source_relations).forEach((r,j)=>{
        if(!source.has(r.target))report("EAI-D014","/source_elements/"+i+"/source_relations/"+j,{reference:r.target});
      }));
      list(a.mappings).forEach((m,i)=>{
        const path="/mappings/"+i;
        if(!source.has(m.source_element_id))report("EAI-D014",path,{reason:"Mapping points outside retained source"});
        if(m.mapping_type!=="none")mapped.add(m.source_element_id);
        list(m.eai_targets).forEach((target,j)=>{
          const kind={skill:"skill",microstructure:"microstructure",ai_action:"action"}[target.type];
          if(kind)idCheck(kind,target.id_or_label,path+"/eai_targets/"+j+"/id_or_label");
        });
        if(m.confidence==="unknown")keep(path+"/confidence",m.confidence);
      });
      for(const e of source)if(!mapped.has(e)&&!unmapped.has(e))report("EAI-D014","/unmapped_source_elements",{source_element:e,reason:"Neither mapped nor explicitly unmapped"});
      for(const e of unmapped){
        if(!source.has(e)||mapped.has(e))report("EAI-D014","/unmapped_source_elements",{source_element:e,reason:"Invalid or conflicting unmapped declaration"});
        else report("EAI-D015","/unmapped_source_elements",{source_element:e});
      }
    }
    list(a.unknowns).forEach((v,i)=>keep("/unknowns/"+i,v));
  }
  // Missing review alone does not mean missing information. Only explicit unknown markers and
  // missing prerequisite data affect information_state. No inference of learning or legal adequacy.
  if(unknown.length)report("EAI-D020",unknown[0].path);
  const scope=coverage(a,p,t,std,stopped);
  const result={profile:p,standard_version:std.version,
    conformance:diagnostics.some(d=>d.effect==="non_conformance")?"non_conformant":"conformant",
    information_state:missing.size?"incomplete":unknown.length?"contains_unknowns":"complete",
    diagnostics,retained_unknowns:unknown,
    extensions:[{namespace:NS,version:TOOL_VERSION,data:{schema_valid:structuralValid,artifact_sha256:sha256(a),
      machine_checks_completed:!stopped,full_profile_evaluated:false,missing_information:[...missing],optional_unresolved:optionalUnresolved,
      ...(!std.canonicalScope?{evaluation_scope:scope}:{})}}]};
  if(std.canonicalScope)result.evaluation_scope=scope;
  const resultSchema=std.schema("conformance-result");
  if(!resultSchema(result))throw new Error("Independent result invalid: "+JSON.stringify(resultSchema.errors));
  return result;
}
export const scopeOf = result => result.evaluation_scope??result.extensions?.find(x=>x.data?.evaluation_scope)?.data.evaluation_scope;
export function decisionView(result){const scope=scopeOf(result);return {automatic_checks:result.conformance,
  information_state:result.information_state,review_status:!scope||!scope.completed||scope.rules_not_decided.some(x=>!["not_applicable","not_required_by_profile"].includes(x.reason))||list(scope.requirements_not_decided).some(x=>!["not_applicable","not_required_by_profile"].includes(x.reason))?"not_fully_evaluated":"scope_evaluated",
  scope:scope??null};}
