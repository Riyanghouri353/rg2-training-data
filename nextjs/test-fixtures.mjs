import {sample,scenarios} from './generator.mjs';
const uri=source=>'data:text/javascript;base64,'+Buffer.from(source).toString('base64');
for (const f of [...Array.from({length:20},(_,i)=>i+60),95]){
 for(let i=0;i<scenarios.length;i++){
  const {files}=sample(f,i);
  const [testPath,testSource]=Object.entries(files).find(([p])=>p.endsWith('.test.mjs'));
  const [sourcePath,source]=Object.entries(files).find(([p])=>p!==testPath);
  const name=sourcePath.split('/').at(-1);
  const replaced=testSource.replace("'./"+name+"'",JSON.stringify(uri(source)));
  if(replaced===testSource)throw Error('wrong import '+testPath);
  await import(uri(replaced+'\n// case '+f+'-'+i));
 }
}
