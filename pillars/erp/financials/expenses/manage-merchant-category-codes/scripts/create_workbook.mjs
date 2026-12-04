#!/usr/bin/env node
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {Workbook, SpreadsheetFile, workbookPython} from '../../scripts/workbook_runtime.mjs';

const args={};
for(let i=2;i<process.argv.length;i++) {
 const flag=process.argv[i];
 if(['--help','--dry-run','--offline-starter'].includes(flag)) args[flag.slice(2)]=true;
 else if(['--output','--snapshot','--environment','--preview','--preview-dir'].includes(flag)&&process.argv[i+1]) args[flag==='--preview-dir'?'preview':flag.slice(2)]=process.argv[++i];
 else throw Error('Unknown or incomplete argument: '+flag);
}
if(args.help || !args.output){console.log('create_workbook.mjs --output FILE.xlsx --snapshot fresh-snapshot.json --environment ENV [--preview DIR] [--dry-run]\n--offline-starter creates the portable form without destination lookup options.');process.exit(0);}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const schema=JSON.parse(await fs.readFile(path.join(root,'references/intake-fields.json'),'utf8'));
let snapshot={types:[],sets:[]};
if(args.snapshot){
 snapshot=JSON.parse(await fs.readFile(args.snapshot,'utf8'));
 const age=Date.now()-Date.parse(snapshot.captured_at);
 if(!args.environment || snapshot.environment!==args.environment || snapshot.task_code!=='EXM_MANAGE_MERCHANT_CATEGORY_CODES'
   || snapshot.complete!==true || snapshot.sets_complete!==true || snapshot.codes_complete!==true
   || !Number.isFinite(age) || age < -60000 || age>3600000) throw Error('Refresh complete references for the selected environment before generating dropdowns.');
 if(snapshot.types.length!==1 || snapshot.types[0].LookupType!=='EXM_MERCHANT_CATEGORY_CODE' || !snapshot.sets.length)throw Error('Exact task lookup and destination sets required.');
 if(new Set(snapshot.sets.map(s=>s.SetCode)).size!==snapshot.sets.length)throw Error('Duplicate set codes.');
}else if(!args['offline-starter'])throw Error('Provide a fresh environment snapshot, or explicitly request the offline starter.');
if(args.snapshot&&args['offline-starter'])throw Error('Choose one workbook mode.');
function publication(mode, payload) {
 const result=spawnSync(workbookPython(),['-E','-s',path.join(root,'scripts/finalize_workbook.py'),args.output,
  ...(args.preview?['--preview-dir',args.preview]:[]),mode],{encoding:'utf8',timeout:60000,
  ...(payload?{input:JSON.stringify(payload)}:{})});
 if(result.status!==0)throw Error('Workbook output preflight/publication failed; select new, unlinked destinations.');
}
publication('--preflight');
if(args['dry-run']){console.log(JSON.stringify({status:'valid',types:snapshot.types.length,sets:snapshot.sets.length,outputWritten:false}));process.exit(0);}
const wb=Workbook.create(), input=wb.worksheets.add(schema.sheet_name);
input.showGridLines=false;input.tabColor='#595959';
input.getRange('A1:J205').format={font:{name:'Arial',size:11,color:'#000000'},verticalAlignment:'center'};
input.getRange('A1:J1').merge();input.getRange('A1').values=[['Manage Merchant Category Codes']];
input.getRange('A1:J1').format={fill:'#595959',font:{name:'Arial',size:16,bold:true,color:'#FFFFFF'},rowHeight:32};
input.getRange('A2:J2').merge();input.getRange('A2').values=[['Enter one code per row. Leave update values blank to keep them. Codes must be text to preserve leading zeros.']];
input.getRange('A3:J3').merge();input.getRange('A3').values=[['* Required identity   † Required for a new code   Dates: YYYY-MM-DD   Blank rows are ignored.']];
input.getRange('A2:J2').format={wrapText:true,rowHeight:38};
input.getRange('A3:J3').format={wrapText:true,rowHeight:24};
const headers=schema.fields.map(f=>f.label+(f.required_for==='always'?' *':f.required_for==='create'?' †':''));
input.getRange('A4:J4').values=[headers];input.getRange('A4:J4').format={fill:'#D9D9D9',font:{name:'Arial',size:11,bold:true,color:'#000000'},wrapText:true,rowHeight:50};
input.getRange('A5:J204').format={fill:'#FFFFFF',rowHeight:24};input.getRange('A5:J204').setNumberFormat('@');
[36,24,32,36,48,14,18,18,20,28].forEach((w,i)=>input.getRangeByIndexes(0,i,204,1).format.columnWidth=w);
input.freezePanes.freezeRows(4);
input.getRange('F5:F204').dataValidation={rule:{type:'list',values:['Yes','No']},errorAlert:{style:'stop',title:'Enabled',message:'Choose Yes or No.'}};
input.getRange('G5:H204').setNumberFormat('yyyy-mm-dd'); input.getRange('I5:I204').setNumberFormat('0');
// Literal helper values share the input sheet; finalization hides L:N.
// Validation points to bounded cell ranges, avoiding Excel's inline-list limit.
input.getRange('L1:N3').setNumberFormat('@');
input.getRange('L1:N1').values=[['Reference capture','Lookup types','Reference data set codes']];
input.getRange('L2').values=[[args.snapshot?args.environment:'Unverified offline starter']];
input.getRange('L3').values=[[args.snapshot?snapshot.captured_at:'Refresh environment values before use']];
const literal=v=>typeof v==='string'&&/^[=+@]/.test(v)?"'"+v:v;
const rows=[...snapshot.sets].sort((a,b)=>a.SetCode.localeCompare(b.SetCode));
if(snapshot.types.length)input.getRange('M5').values=[[literal(snapshot.types[0].LookupType)]];
if(rows.length){input.getRangeByIndexes(4,13,rows.length,1).setNumberFormat('@');input.getRangeByIndexes(4,13,rows.length,1).values=rows.map(s=>[literal(s.SetCode)]);}
if(args.snapshot){
 for(const [col,range]of [['A','$M$5:$M$5'],['C',`$N$5:$N$${4+rows.length}`]])
 input.getRange(`${col}5:${col}204`).dataValidation={rule:{type:'list',formula1:range},errorAlert:{style:'stop',title:'Choose an available value',message:'Choose a listed code. If missing, refresh the workbook from your environment.'}};
}
wb.recalculate();
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:20}});
console.log(errors.ndjson);
const preview=args.preview?Buffer.from(await (await wb.render({sheetName:input.name,range:'A1:J12',scale:1.2})).arrayBuffer()).toString('base64'):null;
const file=await SpreadsheetFile.exportXlsx(wb);
const sidecars=file.sidecars||[];
if(sidecars.length>1||sidecars.some(item=>item.pathSuffix!=='.inspect.ndjson'))throw Error('Unsupported workbook sidecars');
publication('--publish',{workbook:Buffer.from(file.data).toString('base64'),preview,
 inspection:sidecars.length?Buffer.from(sidecars[0].data).toString('base64'):null});
console.log(JSON.stringify({output:args.output,mode:args.snapshot?'environment':'offline-starter',referenceSets:rows.length}));
