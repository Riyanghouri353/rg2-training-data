import {JSDOM,VirtualConsole} from 'jsdom';
import {sample,familyCount} from './generator.mjs';
let passed=0,skippedFamilies=0;const errors=[];
for(let f=50;f<81;f++){
 if(!sample(f,0).domTest){skippedFamilies++;continue;}
 for(const i of [0,117,249,361,499]){
  const s=sample(f,i);const virtualConsole=new VirtualConsole();const issues=[];virtualConsole.on('jsdomError',e=>issues.push(e.message));
  const dom=new JSDOM(s.files['index.html'],{url:'https://demo.example.test/',runScripts:'dangerously',virtualConsole});
  try{const ok=await dom.window.eval(s.domTest);if(!ok||issues.length)throw Error('Assertion failed '+issues.join('; '));passed++;}
  catch(e){errors.push({skill:s.skill,i,error:e.message});}
  finally{dom.window.close();}
 }
}
console.log(JSON.stringify({passed,skippedFamilies,errors},null,2));if(errors.length)process.exitCode=1;
