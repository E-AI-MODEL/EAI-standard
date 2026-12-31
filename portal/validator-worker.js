// The same pinned reference validator as the REST API, executed on the visitor's device.
// Only the static runtime and source bundle are fetched. Case text is never sent over HTTP.
const RUNTIME = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
let ready = null, expectedSource = null, busy = false;
const hex = raw => Array.from(new Uint8Array(raw), b=>b.toString(16).padStart(2,'0')).join('');
async function boot(commit, id) {
  postMessage({type:'progress',id,stage:'source'});
  const response = await fetch(new URL('./validator-bundle.json', import.meta.url));
  if (!response.ok) throw new Error('Source bundle unavailable');
  const bundle = await response.json();
  if (bundle.standard_version !== '0.6.0' || bundle.source_commit !== commit) throw new Error('Source version mismatch');
  const paths = new Set(), files = [];
  for (const f of bundle.files) {
    if (paths.has(f.path) || f.path.includes('..') || !/^(?:standard\/[a-zA-Z0-9._-]+|schemas\/[a-zA-Z0-9._-]+|registries\/(?:skills|microstructures|remediation)\/[a-zA-Z0-9._-]+|implementations\/reference-validator\/eai_validator\.py|bridge\.py)$/.test(f.path)) throw new Error('Unexpected bundle path');
    const bytes = new TextEncoder().encode(f.text);
    if (hex(await crypto.subtle.digest('SHA-256',bytes)) !== f.sha256) throw new Error('Source checksum mismatch');
    paths.add(f.path); files.push({path:f.path, bytes});
  }
  for (const p of ['standard/public-interface.yaml','implementations/reference-validator/eai_validator.py','bridge.py']) if(!paths.has(p)) throw new Error('Required source is missing');
  postMessage({type:'progress',id,stage:'runtime'});
  const {loadPyodide} = await import(RUNTIME+'pyodide.mjs');
  const py = await loadPyodide({indexURL:RUNTIME});
  await py.loadPackage(['pyyaml','jsonschema']);
  for (const f of files) {
    const path='/eai/'+f.path;
    py.FS.mkdirTree(path.slice(0,path.lastIndexOf('/')));
    py.FS.writeFile(path,f.bytes);
  }
  await py.runPythonAsync(`import sys, importlib.metadata\nsys.path[:0] = ['/eai', '/eai/implementations/reference-validator']\nsys.dont_write_bytecode = True\nassert importlib.metadata.version('PyYAML') == '6.0.3'\nassert importlib.metadata.version('jsonschema') == '4.26.0'\nimport bridge\nassert bridge.CANON.version == '0.6.0'`);
  return py;
}
self.addEventListener('message', async ({data})=>{
  const {id,commit,raw,profile}=data??{};
  if (busy || !Number.isInteger(id) || typeof raw!=='string' || typeof profile!=='string' || !/^[a-f0-9]{40}$/.test(commit??'')) return;
  if (new TextEncoder().encode(raw).byteLength>262144) {postMessage({type:'result',id,ok:false,error:'JSON input exceeds 262144 bytes'});return;}
  busy=true;
  try {
    if(expectedSource!==null && expectedSource!==commit) throw new Error('Different standard source; reload the checker');
    expectedSource=commit;
    ready ??= boot(commit,id);
    const py=await ready;
    postMessage({type:'progress',id,stage:'check'});
    py.globals.set('eai_raw',raw); py.globals.set('eai_profile',profile);
    let result;
    try {result=JSON.parse(await py.runPythonAsync('bridge.check(eai_raw, eai_profile)'));}
    finally {py.globals.delete('eai_raw');py.globals.delete('eai_profile');}
    postMessage({type:'result',id,...result,source_commit:commit});
  } catch (error) {
    ready=null;expectedSource=null;
    postMessage({type:'failure',id,error:'The browser validator could not complete the check.'});
  } finally {busy=false;}
});
