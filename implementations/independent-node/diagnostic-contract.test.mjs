import {test} from 'node:test';
import assert from 'node:assert/strict';
import {compareDiagnosticContracts} from './diagnostic-contract.mjs';
const d={code:'EAI-D015',severity:'info',effect:'none',path:'/unmapped_source_elements'};
const e={code:'EAI-D023',severity:'error',effect:'non_conformance',related_rule:'EAI-R029',path:'/dimensions/0'};
const registry=new Map([['EAI-D015',d],['EAI-D023',e]]), result=(...diagnostics)=>({diagnostics});
test('canonical diagnostic effect and severity must agree in actual outputs',()=>{
  const counterfeit={...d,severity:'error',effect:'non_conformance',path:'/other'};
  const match=compareDiagnosticContracts(result(d),result(counterfeit),registry,'CP-04');
  assert.equal(match.compatible,false);assert.equal(match.reference.violations[0].reason,'severity_effect_mismatch');assert.equal(match.path_observations.length,1);
  assert.equal(compareDiagnosticContracts(result(counterfeit),result(),registry,'CP-04').compatible,false);
});
test('only the correctly encoded optional CP-04 diagnostic can differ in presence',()=>{
  assert.equal(compareDiagnosticContracts(result(d,d),result(),registry,'CP-04').compatible,true);
  assert.equal(compareDiagnosticContracts(result(d),result(),registry,'CP-01').compatible,false);
  assert.equal(compareDiagnosticContracts(result(e),result(),registry,'CP-07').compatible,false);
});
test('path representation is recorded rather than equated or used as a code substitute',()=>{
  const x=compareDiagnosticContracts(result(e),result({...e,path:'$.dimensions[0]'}),registry,'CP-07');assert.equal(x.compatible,true);assert.equal(x.path_observations.length,1);
  assert.equal(compareDiagnosticContracts(result(e),result({...e,related_rule:'EAI-R012'}),registry,'CP-07').compatible,false);
});
test('unknown reserved canonical code cannot be accepted by matching on both sides',()=>{
  const fake={...d,code:'EAI-D999'};assert.equal(compareDiagnosticContracts(result(fake),result(fake),registry,'CP-04').compatible,false);
});
