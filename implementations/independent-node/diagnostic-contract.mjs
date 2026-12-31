// Cross-implementation evidence gate: a matching code alone cannot establish compatible effects.
export function inspectDiagnostics(result, codebook) {
  const violations = [];
  const byCode = new Map();
  for (const d of result.diagnostics) {
    const canonical = codebook.get(d.code);
    if (!canonical && /^EAI-D[0-9]+$/.test(d.code)) violations.push({code:d.code,reason:"unknown_reserved_code"});
    if (canonical) {
      if (d.severity !== canonical.severity || d.effect !== canonical.effect)
        violations.push({code:d.code,reason:"severity_effect_mismatch",actual:[d.severity,d.effect],expected:[canonical.severity,canonical.effect]});
      if (d.related_rule != null && d.related_rule !== (canonical.related_rule ?? null))
        violations.push({code:d.code,reason:"related_rule_mismatch",actual:d.related_rule,expected:canonical.related_rule??null});
    }
    const row = byCode.get(d.code) ?? {semantics:new Set(),paths:new Set()};
    row.semantics.add(JSON.stringify([d.severity,d.effect]));
    row.paths.add(d.path ?? null);
    byCode.set(d.code,row);
  }
  return {violations,by_code:[...byCode.entries()].sort(([a],[b])=>a.localeCompare(b)).map(([code,row])=>({code,semantics:[...row.semantics].sort(),paths:[...row.paths].sort((a,b)=>String(a).localeCompare(String(b))) }))};
}
export function compareDiagnosticContracts(left,right,codebook,profile) {
  const a=inspectDiagnostics(left,codebook),b=inspectDiagnostics(right,codebook);
  const l=new Map(a.by_code.map(x=>[x.code,x])),r=new Map(b.by_code.map(x=>[x.code,x]));
  const differences=[], path_observations=[];
  for (const code of new Set([...l.keys(),...r.keys()])) {
    const x=l.get(code), y=r.get(code);
    if (x&&y) {
      if (JSON.stringify(x.semantics)!==JSON.stringify(y.semantics)) differences.push({code,reason:"semantic_disagreement",left:x.semantics,right:y.semantics});
      if (JSON.stringify(x.paths)!==JSON.stringify(y.paths)) path_observations.push({code,left:x.paths,right:y.paths});
    } else {
      // CP-04 permits an optional informational message about unmapped elements. Validate its
      // actual metadata on the side emitting it, not just the code's registry definition.
      const actual=(x??y).semantics, expected=codebook.get(code);
      if (!(profile==="CP-04"&&code==="EAI-D015"&&expected?.severity==="info"&&expected?.effect==="none"&&actual.length===1&&actual[0]===JSON.stringify(["info","none"])))
        differences.push({code,reason:"diagnostic_presence_disagreement",left:x?.semantics??null,right:y?.semantics??null});
    }
  }
  return {compatible:!a.violations.length&&!b.violations.length&&!differences.length,independent:a,reference:b,differences,path_observations};
}
