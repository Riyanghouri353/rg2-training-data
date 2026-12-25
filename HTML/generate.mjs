import {writeFileSync,mkdirSync} from 'node:fs';import {createHash} from 'node:crypto';import {familyCount,scenarios,sample,shard} from './generator.mjs';
const root=process.argv[2]??'out';
mkdirSync(root+'/data',{recursive:true});
const manifest={version:1,target:'HTML5, CSS, modern vanilla JavaScript',total_records:0,families:familyCount,scenarios:scenarios.length,synthetic:true,files:[],category_counts:{},difficulty_counts:{},total_bytes:0};
const ids=new Set(),prompts=new Set(),answers=new Set();
for(let f=0;f<familyCount;f++){
 const content=shard(f);const name='data/part-'+String(f+1).padStart(3,'0')+'.jsonl';
 const buffer=Buffer.from(content);const rows=content.trimEnd().split('\n').map(JSON.parse);if(rows.length!==500)throw Error(name);
 for(const row of rows){const [u,a]=row.messages;for(const [key,set,val] of [['ID',ids,row.id],['prompt',prompts,u.content],['answer',answers,a.content]]){if(set.has(val))throw Error('duplicate '+key+' '+row.id);set.add(val);}
 manifest.category_counts[row.category]=(manifest.category_counts[row.category]??0)+1;
 manifest.difficulty_counts[row.difficulty]=(manifest.difficulty_counts[row.difficulty]??0)+1;
 }
 const sha256=createHash('sha256').update(buffer).digest('hex');const git_blob_sha1=createHash('sha1').update('blob '+buffer.length+'\0').update(buffer).digest('hex');
 manifest.files.push({path:name,records:rows.length,family:rows[0].subcategory,sha256,git_blob_sha1,bytes:buffer.length});
 manifest.total_records+=rows.length;manifest.total_bytes+=buffer.length;
 writeFileSync(root+'/'+name,buffer);
}
if(manifest.total_records!==50000)throw Error('Count');writeFileSync(root+'/manifest.json',JSON.stringify(manifest,null,2)+'\n');console.log(JSON.stringify({...manifest,files:undefined}));
