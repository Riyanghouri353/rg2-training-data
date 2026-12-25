import {parse} from 'parse5';
import * as csstree from 'css-tree';
import vm from 'node:vm';
import {sample,scenarios,familyCount} from './generator.mjs';
let html=0,css=0,scripts=0,logicFiles=0;const errors=new Map();
for(let f=0;f<familyCount;f++)for(let i=0;i<scenarios.length;i++){
 const s=sample(f,i);
 try{
  if(!s.files['index.html']){logicFiles+=Object.keys(s.files).length;continue;}
  html++;
  const doc=parse(s.files['index.html'],{onParseError(e){throw Error('HTML '+e.code);}});
  const ids=new Map(),refs=[];
  function walk(node){
    if(node.tagName){
      const attrs=Object.fromEntries((node.attrs??[]).map(a=>[a.name,a.value]));
      if(attrs.id){if(ids.has(attrs.id))throw Error('Duplicate id '+attrs.id);ids.set(attrs.id,node.tagName);}
      for(const attr of ['for','aria-controls','aria-labelledby','aria-describedby'])if(attrs[attr])refs.push(...attrs[attr].split(/\s+/));
      if(attrs.href?.startsWith('#')&&attrs.href.length>1)refs.push(attrs.href.slice(1));
      if(node.tagName==='style'){css++;csstree.parse(node.childNodes.map(x=>x.value??'').join(''),{onParseError(e){throw e;}});}
      if(node.tagName==='script'){scripts++;new vm.Script(node.childNodes.map(x=>x.value??'').join(''));}
    }
    for(const child of node.childNodes??[])walk(child);
  }
  walk(doc);for(const ref of refs)if(!ids.has(ref))throw Error('Missing referenced id '+ref);
 }catch(e){if(!errors.has(f))errors.set(f,{skill:s.skill,example:i,error:e.message});}
}
console.log(JSON.stringify({html,css,scripts,logicFiles,errors:[...errors]},null,2));if(errors.size)process.exitCode=1;
