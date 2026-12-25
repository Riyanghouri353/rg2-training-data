import {sample,scenarios,familyCount} from './generator.mjs';
const uri=source=>'data:text/javascript;base64,'+Buffer.from(source).toString('base64');
let passed=0;const errors=new Map();
for(let f=81;f<familyCount;f++)for(let i=0;i<scenarios.length;i++){
 const {files,skill}=sample(f,i);
 const [testPath,testSource]=Object.entries(files).find(([p])=>p.endsWith('.test.mjs'));
 const [sourcePath,source]=Object.entries(files).find(([p])=>p!==testPath);
 try{const replaced=testSource.replace("'./"+sourcePath+"'",JSON.stringify(uri(source)));if(replaced===testSource)throw Error('wrong import');await import(uri(replaced+'\n// case '+f+'-'+i));passed++;}catch(e){if(!errors.has(f))errors.set(f,{skill,i,error:e.message});}
}
console.log(JSON.stringify({passed,errors:[...errors]},null,2));if(errors.size)process.exitCode=1;
