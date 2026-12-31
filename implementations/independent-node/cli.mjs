import {resolve} from "node:path";
import {fileURLToPath} from "node:url";
import {loadStandard,readArtifact,validate,decisionView} from "./validator.mjs";
const args=process.argv.slice(2);
const option=(name,fallback)=>{const index=args.indexOf(name);return index===-1?fallback:args[index+1];};
const root=option("--root",fileURLToPath(new URL("../../",import.meta.url)));
const profile=option("--profile"),artifact=args[0];
if(!artifact||!profile||args.includes("--help")){
 console.error("Usage: node cli.mjs ARTIFACT --profile CP-01 [--root STANDARD_CHECKOUT] [--summary]");process.exit(args.includes("--help")?0:2);
}
try {
 const result=validate(readArtifact(resolve(artifact)),profile,loadStandard(root));
 console.log(JSON.stringify(args.includes("--summary")?decisionView(result):result,null,2));
 process.exitCode=result.conformance==="non_conformant"?1:0;
} catch(error){console.error(error.message);process.exitCode=2;}
