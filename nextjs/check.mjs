import ts from 'typescript';
import {scenarios,sample,familyCount} from './generator.mjs';
const errors=new Map();
let files=0;
for(let f=0;f<familyCount;f++) for(let i=0;i<scenarios.length;i++){
 const s=sample(f,i);
 for(const [name,code] of Object.entries(s.files)){
  if(name.endsWith('.css'))continue;
  files++;
  const sf=ts.createSourceFile(name,code,ts.ScriptTarget.Latest,true);
  if(sf.parseDiagnostics.length&&!errors.has(f))errors.set(f,{skill:s.skill,name,example:i,issues:sf.parseDiagnostics.map(d=>({position:d.start,message:ts.flattenDiagnosticMessageText(d.messageText,' ')})),code});
 }
}
console.log(JSON.stringify({files,errors:[...errors]},null,2));
if(errors.size)process.exitCode=1;
