import fs from 'node:fs/promises';
import {Workbook, SpreadsheetFile} from '../../learning-management-common/scripts/learning_spreadsheet.cjs';

if(process.argv.includes('--help')){
 console.log('Usage: node build-configuration-workbook.mjs AREA OUTPUT_DIR --task defaults|background [--dry-run] < input.json\nInput: environment, current, attributes, extractedAt, lookups (type to [{code,meaning}]). No network calls. Supply only enabled, effective lookup entries from Core GET. Run once per task to provide both templates.');
 process.exit(0);
}
const taskIndex=process.argv.indexOf('--task');
const selectedTask=taskIndex<0?undefined:process.argv[taskIndex+1];
if(!['defaults','background'].includes(selectedTask))throw Error('Required --task defaults or background');
const outputName=selectedTask==='defaults'?'Configure-Learning-Defaults':'Configure-Background-Processing';

// Tenant data is received through stdin and retained in memory only.
const input = JSON.parse(await new Promise(resolve => {let s='';process.stdin.setEncoding('utf8');process.stdin.on('data',x=>s+=x);process.stdin.on('end',()=>resolve(s));}));
const area = process.argv[2];
const outputDir = process.argv[3];
const labels = JSON.parse(await fs.readFile(`${area}/references/workbook-labels.json`,'utf8'));

// Apply the bundled UI label catalog over descriptive fallbacks.
// Read relative to AREA so the builder can still run from a temporary runtime.
const uiLabels=JSON.parse(await fs.readFile(`${area}/references/ui-labels.json`,'utf8'));
for(const [name,mapping] of Object.entries(uiLabels.mappings)){
 if(!labels[name]||typeof mapping.label!=='string'||!mapping.label.trim())
  throw Error(`Invalid UI label mapping: ${name}`);
 labels[name]={...labels[name],label:mapping.label,...(mapping.group?{group:mapping.group}:{}),
  ...(mapping.valueLabels?{valueLabels:mapping.valueLabels}:{}),source:'Verified UI label',labelConfirmed:true};
}

const wb=Workbook.create();
let sheets=[['defaults','Learning Defaults','configure-learning-defaults'],['background','Background Processing','configure-background-processing']];
let fields=[];
for(const [task,sheet,folder] of sheets) {
 const data=JSON.parse(await fs.readFile(`${area}/${folder}/references/fields.json`,'utf8'));
 for(const f of data.fields){if(!labels[f.name])throw Error(`Missing label: ${f.name}`);fields.push({...f,...labels[f.name],task,sheet});}
}
const liveAttrs=new Map(input.attributes.map(x=>[x.name,x]));
const liveNames=input.attributes.filter(x=>x.name!=='configKeyId').map(x=>x.name);
const missing=liveNames.filter(x=>!fields.some(f=>f.name===x));
if(missing.length)throw Error('Unmapped live attributes: '+missing.join(','));
fields=fields.filter(f=>f.task===selectedTask);
sheets=sheets.filter(s=>s[0]===selectedTask);
// Omit Configure Evaluation and server-owned read-only properties.
fields=fields.filter(f=>!f.name.startsWith('evaluation')&&f.availability?.status==='supported'
 &&f.updatable!==false&&liveAttrs.get(f.name)?.updatable!==false);
if(fields.some(f=>!(f.name in input.current)))throw Error('Current values missing');
for(const f of fields){
 if(f.name==='catalogManagerCourseCompletionConflictRule')f.lookup_type='ORA_AC_COMPL_CONFLICT_RULES';
 if(f.name==='catalogManagerPathCompletionConflictRule')f.lookup_type='ORA_WLF_CM_PATH_CONF_RULE';
}
const lookupRows=[];
const lookupOptions=new Map();
function choices(f){
 let rows=input.lookups?.[f.lookup_type]??[];
 // UI choice wording is distinct from the REST lookup meaning and wire code.
 if(f.valueLabels)rows=rows.map(r=>({...r,meaning:f.valueLabels[r.code]??r.meaning}));
 if(/CourseCompletionExpirationRule$/.test(f.name))rows=rows.filter(r=>['ORA_EXEMPT_LEARNING','ORA_RETAKE_LEARNING'].includes(r.code));
 if(/CourseCompletionConflictRule$/.test(f.name))rows=rows.filter(r=>['ORA_ALLOW_LEARNER_CLAIM_COMPL','ORA_FORCE_RETAKE_EXP_COMPL_DD'].includes(r.code));
 if(/PathCompletionConflictRule$/.test(f.name)){
  const aliases={ORA_SKIP_CREATE_ASSIGNMENT:'SKIP_CREATING_NEW_ASSIGNMENT',ORA_ASSIGN_NEW_AUTO_COMPLETE:'ASSIGN_NEW_AND_AUTO_COMPLETE'};
  const legacy=Object.values(aliases).includes(input.current[f.name]);
  rows=rows.filter(r=>r.code in aliases).map(r=>({...r,code:legacy?aliases[r.code]:r.code}));
 }
 return rows;
}
for(const f of fields.filter(f=>f.lookup_type)){
 const rows=choices(f);
 if(new Set(rows.map(r=>r.meaning.toLowerCase())).size!==rows.length)throw Error(`Ambiguous lookup names: ${f.lookup_type}`);
 if(!rows.length)continue;
 for(const r of rows)lookupRows.push([f.name,f.lookup_type,r.meaning,r.code]);
 const names=rows.map(r=>r.meaning);
 if(names.join(',').length>255||names.some(v=>/[",]/.test(v)))throw Error(`Lookup names cannot use an inline Excel list: ${f.name}`);
 lookupOptions.set(f.name,names);
}
if(process.argv.includes('--dry-run')){
 console.log(JSON.stringify({status:'validated',settings:fields.length,lookupMappings:lookupRows.length,unresolved:fields.filter(f=>f.lookup_type&&!choices(f).length).map(f=>f.name),verifiedUiLabels:fields.filter(f=>f.labelConfirmed).length,unconfirmedUiLabels:fields.filter(f=>!f.labelConfirmed).map(f=>f.name)}));
 process.exit(0);
}
function display(f,value){
 if(value===null||value===undefined)return null;
 if(f.lookup_type)return choices(f).find(r=>r.code===String(value))?.meaning??String(value);
 if(/(MaximumParallelJobs|MaximumThreads|MaximumConcurrentProcesses|Days|Percent)$/.test(f.name)&&/^-?\d+(\.\d+)?$/.test(String(value)))return Number(value);
 return String(value);
}
function guidance(f){
 let text=f.lookup_type?(choices(f).length?'Select a name. The skill resolves its lookup code before Data Loader submission.':'Lookup returned no values. Existing code preserved; changes require resolved lookup evidence.'):/Id$/.test(f.name)?'Enter an existing identifier as text; identity is validated before loading.':f.description;
 if(!f.labelConfirmed&&f.source!=='Documented UI label')text+=' UI label not confirmed; a descriptive setting name is shown.';
 return text;
}
function base(sheet,lastCol,lastRow){
 sheet.showGridLines=false;
 sheet.getRange(`A1:${lastCol}${lastRow}`).format.font={name:'Arial',size:11,color:'#243247'};
 sheet.getRange(`A1:${lastCol}${lastRow}`).format.verticalAlignment='center';
 sheet.getRange(`A1:${lastCol}${lastRow}`).format.rowHeight=32;
}
function header(s,range){s.getRange(range).format={fill:'#243B53',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},rowHeight:28};}
for(const [task,title] of sheets){
 const s=wb.worksheets.add(title);const own=fields.filter(f=>f.task===task);const end=own.length+6;
 base(s,'D',end);s.tabColor='#334E68';
 s.getRange('A2').values=[[title]];s.getRange('A2').format.font={size:16,bold:true};
 s.getRange('A3').values=[['Edit yellow Value cells, then return this workbook to the skill for validation and Data Loader approval.']];
 s.getRange('A4').values=[['Blank means unchanged. Configure Evaluation settings are excluded from this template.']];
 s.getRange('A5').values=[[`Environment: ${input.environment} | Configuration: ${input.current.configKeyId} | Extracted UTC: ${input.extractedAt}`]];
 s.getRange('A6:D6').values=[['Section','Setting','Value','Input guidance']];header(s,'A6:D6');
 s.getRange(`A7:D${end}`).values=own.map(f=>[f.group,f.label,display(f,input.current[f.name]),guidance(f)]);
 s.getRange(`C7:C${end}`).format.numberFormat='@';
 s.getRange(`C7:C${end}`).format.fill='#FFF2CC';
 s.getRange(`A7:B${end}`).format.wrapText=true;s.getRange(`D7:D${end}`).format.wrapText=true;
 for(let i=0;i<own.length;i++){
  const r=i+7,f=own[i];const val=display(f,input.current[f.name]);
  if(typeof val==='number')s.getRange(`C${r}`).format.numberFormat=Number.isInteger(val)?'0':'0.0';
  if(lookupOptions.has(f.name))s.getRange(`C${r}`).dataValidation={rule:{type:'list',values:lookupOptions.get(f.name)}};
 }
 s.getRange(`C7:C${end}`).format.wrapText=true;
 for(const [col,width] of [['A',32],['B',66],['C',44],['D',68]])s.getRange(`${col}1:${col}${end}`).format.columnWidth=width;
 s.getRange(`A7:D${end}`).format.rowHeight=48;
 s.freezePanes.freezeRows(6);
 s.tables.add(`A6:D${end}`,true,task==='defaults'?'DefaultsSettings':'BackgroundSettings').style='TableStyleLight1';
}
wb.recalculate();
const scan=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:10},summary:'Formula errors'});
console.log(scan.ndjson);
await fs.mkdir(outputDir,{recursive:true});
for(const [sheet,range] of [['Learning Defaults','A1:D15'],['Background Processing','A1:D14']]){
 if(!wb.worksheets.items.some(s=>s.name===sheet))continue;
 const img=await wb.render({sheetName:sheet,range,scale:1,format:'png'});
 await fs.writeFile(`${outputDir}/${outputName}-${sheet.replaceAll(' ','-')}.png`,new Uint8Array(await img.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(`${outputDir}/${outputName}.xlsx`);
console.log(JSON.stringify({task:selectedTask,settings:fields.length,sheets:wb.worksheets.items.map(s=>s.name),output:`${outputDir}/${outputName}.xlsx`}));
