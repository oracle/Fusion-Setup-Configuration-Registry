#!/usr/bin/env node
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {Workbook, SpreadsheetFile, workbookPython} from '../../scripts/workbook_runtime.mjs';
const a={};
for(let i=2;i<process.argv.length;i++){
 const k=process.argv[i];
 if(['--help','--dry-run','--offline-starter'].includes(k))a[k.slice(2)]=true;
 else if(['--snapshot','--environment','--output','--preview-dir'].includes(k)&&process.argv[i+1])a[k.slice(2)]=process.argv[++i];
 else throw Error('Unknown or incomplete argument: '+k);
}
if(a.help||!a.output){console.log('create_workbook.mjs --snapshot FILE --environment ENV --output FILE.xlsx [--preview-dir DIR] [--dry-run]\nUse --offline-starter instead of --snapshot for a portable form without destination choices.');process.exit(0);}
let snapshot={types:[],sets:[],authorized_types:[]};
if(a.snapshot){
 snapshot=JSON.parse(await fs.readFile(a.snapshot,'utf8'));const age=Date.now()-Date.parse(snapshot.captured_at);
 if(snapshot.task_code!=='EXM_MANAGE_DETAIL_TRANSACTION_CODES'||snapshot.environment!==a.environment||snapshot.complete!==true||snapshot.types_complete!==true||snapshot.sets_complete!==true||!Number.isFinite(age)||age < -60000||age>3600000)throw Error('Refresh complete references for the selected environment.');
 if(!Array.isArray(snapshot.types)||!Array.isArray(snapshot.sets)||!Array.isArray(snapshot.authorized_types))throw Error('Malformed reference collections.');
}else if(!a['offline-starter'])throw Error('A fresh snapshot or explicit --offline-starter is required.');
if(a.snapshot&&a['offline-starter'])throw Error('Choose exactly one workbook mode.');
const types=snapshot.types.filter(t=>snapshot.authorized_types.includes(t.LookupType)&&String(t.ViewApplicationId)==='0').map(t=>t.LookupType).sort();
const sets=snapshot.sets.filter(s=>String(s.SetId)==='0').map(s=>s.SetCode);
if(a.snapshot&&(!types.includes('EXM_MC_PRODUCT_CODE')||sets.length!==1||new Set(types).size!==types.length))throw Error('Task anchor or compatible reference set is missing or ambiguous.');
function publication(mode,payload){
 const script=path.join(path.dirname(fileURLToPath(import.meta.url)),'finalize_workbook.py');
 const result=spawnSync(workbookPython(),['-E','-s',script,a.output,
  ...(a['preview-dir']?['--preview-dir',a['preview-dir']]:[]),mode],
  {encoding:'utf8',timeout:60000,...(payload?{input:JSON.stringify(payload)}:{})});
 if(result.status!==0)throw Error('Workbook output preflight/publication failed; select new, unlinked destinations.');
}
publication('--preflight');
if(a['dry-run']){console.log(JSON.stringify({status:'valid',lookupTypes:types.length,compatibleSets:sets.length,outputWritten:false}));process.exit(0);}
const wb=Workbook.create();
const specs=[
 {name:'Product Codes',title:'Manage Corporate Card Issuer Product Codes',headers:['Lookup Type *','Lookup Code *','Reference Data Set Code *','Meaning †','Description','Enabled?','Start Date','End Date','Display Sequence','Tag'],widths:[35,25,32,37,48,14,18,18,20,28],notes:['Enter one code per row. Keep identifiers as text. Blank update fields retain their current values.','* Required identity   † Required for new codes   Dates: YYYY-MM-DD. Select an existing lookup type.']}
];
const literal=v=>typeof v==='string'&&/^[=+@]/.test(v)?"'"+v:v;
for(const spec of specs){
 const s=wb.worksheets.add(spec.name),last=String.fromCharCode(64+spec.headers.length);s.showGridLines=false;s.tabColor='#595959';
 s.getRange(`A1:${last}204`).format={font:{name:'Arial',size:11,color:'#000000'},verticalAlignment:'center'};
 for(const [row,text]of [[1,spec.title],[2,spec.notes[0]],[3,spec.notes[1]]]){s.getRange(`A${row}:${last}${row}`).merge();s.getRange(`A${row}`).values=[[text]];}
 s.getRange(`A1:${last}1`).format={fill:'#595959',font:{name:'Arial',size:16,bold:true,color:'#FFFFFF'},rowHeight:32};s.getRange(`A2:${last}3`).format={wrapText:true,rowHeight:38};
 s.getRange(`A4:${last}4`).values=[spec.headers];s.getRange(`A4:${last}4`).format={fill:'#D9D9D9',font:{name:'Arial',size:11,bold:true},wrapText:true,rowHeight:50};
 s.getRange(`A5:${last}204`).format={fill:'#FFFFFF',rowHeight:24};s.getRange(`A5:${last}204`).format.borders={preset:'all',style:'thin',color:'#B7B7B7'};s.getRange(`A5:${last}204`).setNumberFormat('@');s.freezePanes.freezeRows(4);spec.widths.forEach((width,i)=>s.getRangeByIndexes(0,i,204,1).format.columnWidth=width);
 s.getRange('X1:Y3').setNumberFormat('@');s.getRange('X1:Y1').values=[['Environment lookup choices','Compatible reference data sets']];s.getRange('X2').values=[[a.environment||'Offline starter: refresh before use']];s.getRange('X3').values=[[a.snapshot?snapshot.captured_at:'No destination choices captured']];
 if(types.length){s.getRangeByIndexes(4,23,types.length,1).setNumberFormat('@');s.getRangeByIndexes(4,23,types.length,1).values=types.map(t=>[literal(t)]);s.getRange('A5:A204').dataValidation={rule:{type:'list',formula1:`$X$5:$X$${types.length+4}`},errorAlert:{style:'stop',title:'Choose an existing lookup type',message:'Select a current product-code type or refresh references. Lookup-type creation and label edits are unsupported.'}};}
 if(spec.name==='Product Codes'){
  if(sets.length){s.getRangeByIndexes(4,24,sets.length,1).setNumberFormat('@');s.getRangeByIndexes(4,24,sets.length,1).values=sets.map(c=>[literal(c)]);s.getRange('C5:C204').dataValidation={rule:{type:'list',formula1:`$Y$5:$Y$${sets.length+4}`},errorAlert:{style:'stop',title:'Choose a compatible set',message:'Select a listed destination code or refresh references.'}};}
  s.getRange('F5:F204').dataValidation={rule:{type:'list',values:['Yes','No']},errorAlert:{style:'stop',title:'Enabled?',message:'Select Yes or No.'}};s.getRange('G5:H204').setNumberFormat('yyyy-mm-dd');s.getRange('I5:I204').setNumberFormat('0');
 }
}
wb.recalculate();
const errorScan=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:20}});console.log(errorScan.ndjson);
const preview=a['preview-dir']?Buffer.from(await(await wb.render({sheetName:'Product Codes',range:'A1:J10',scale:1.2})).arrayBuffer()).toString('base64'):null;
const file=await SpreadsheetFile.exportXlsx(wb),sidecars=file.sidecars||[];
if(sidecars.length>1||sidecars.some(item=>item.pathSuffix!=='.inspect.ndjson'))throw Error('Unsupported workbook sidecars');
publication('--publish',{workbook:Buffer.from(file.data).toString('base64'),preview,
 inspection:sidecars.length?Buffer.from(sidecars[0].data).toString('base64'):null});
console.log(JSON.stringify({output:a.output,mode:a.snapshot?'environment':'offline-starter',lookupTypes:types.length,compatibleSets:sets.length}));
