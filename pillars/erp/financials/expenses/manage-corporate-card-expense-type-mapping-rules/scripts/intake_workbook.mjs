// Invoke through the installed spreadsheet runtime. No network or Fusion writes.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';
import {publishWorkbookFiles, validateWorkbookInput, validateWorkbookPaths} from './workbook_paths.mjs';

const args={};
if(process.argv.includes('--help')){
  console.log('intake_workbook.mjs --python BUNDLED_PYTHON --references SNAPSHOT --baseline ZIP --environment NAME --output XLSX --preview-dir DIR [--installed-capture DIR --repository REPO --properties PROFILE] [--model JSON]');
  process.exit(0);
}
for(let i=2;i<process.argv.length;i+=2){
  if(!process.argv[i].startsWith('--') || !process.argv[i+1])throw new Error('Expected --option value');
  args[process.argv[i].slice(2)]=process.argv[i+1];
}
for(const key of ['python','references','baseline','environment','output','preview-dir'])if(!args[key])throw new Error('Missing '+key);
const {output,preview,project}=await validateWorkbookPaths(args.output,args['preview-dir']);
const repository = await fs.realpath(fileURLToPath(new URL('../../../../../../', import.meta.url)));
if (path.dirname(project) !== path.join(repository, 'project')) throw new Error('Select a project in this repository');
const python = await fs.realpath(args.python);
const baseline = await validateWorkbookInput(args.baseline, project, ['exports', 'artifacts']);
const references = await validateWorkbookInput(args.references, project, ['artifacts']);
const modelPath = args.model ? await validateWorkbookInput(args.model, project, ['artifacts']) : null;
const baselineHash=crypto.createHash('sha256').update(await fs.readFile(baseline)).digest('hex');
const captureArgs=[];
if(args['installed-capture']){
  if(!args.repository||!args.properties)throw new Error('Select the repository and profile for installed-language verification');
  captureArgs.push('--installed-capture',args['installed-capture'],'--repository',args.repository,
    '--project',project,'--properties',args.properties);
}
const languageResult=spawnSync(python,['-B',fileURLToPath(new URL('./workbook_languages.py',import.meta.url)),
  '--baseline',baseline,'--environment',args.environment,'--expected-sha256',baselineHash,
  '--references',references,...captureArgs],{encoding:'utf8',maxBuffer:10_000_000,timeout:60000});
if(languageResult.error || languageResult.status!==0){
  const message=languageResult.stderr?.trim();
  if(message==='Default and source-code choices require verified Fusion date context.')throw new Error(message);
  throw new Error('Cannot verify lookup and language choices for the exact baseline');
}
const languageEvidence=JSON.parse(languageResult.stdout);
const installed=languageEvidence.installedLanguages??[];
if(languageEvidence.baselineSha256!==baselineHash || crypto.createHash('sha256').update(await fs.readFile(baseline)).digest('hex')!==baselineHash)throw new Error('Baseline changed during reference verification');
const types=languageEvidence.types.sort((a,b)=>a.LookupType.localeCompare(b.LookupType));
const byCode=(a,b)=>a.LookupCode.localeCompare(b.LookupCode);
const wb=Workbook.create();
const languageKeys=new Set();
const languages=[...languageEvidence.ruleLanguages].sort((a,b)=>a.Name.localeCompare(b.Name)||a.SourceLookupType.localeCompare(b.SourceLookupType)||a.Language.localeCompare(b.Language));
const namesToTypes=new Map();
for(const row of languages){
  const key=JSON.stringify([row.SourceLookupType,row.Name,row.Language]);
  if(typeof row.Name!=='string'||!row.Name||typeof row.SourceLookupType!=='string'||!row.SourceLookupType||row.SourceLookupType.length>30||typeof row.Language!=='string'||!/^[A-Za-z0-9_-]{1,4}$/.test(row.Language)||languageKeys.has(key))throw new Error('Invalid or duplicate rule language choice');
  if(namesToTypes.has(row.Name)&&namesToTypes.get(row.Name)!==row.SourceLookupType)throw new Error('Ambiguous rule name in language choices');
  namesToTypes.set(row.Name,row.SourceLookupType);languageKeys.add(key);
}
const sheets=Object.fromEntries(['Mapping Rules','Code Mappings','Lookup Types','Source Codes','Card Expense Types','Description Languages'].map(n=>[n,wb.worksheets.add(n)]));
const safe=v=>typeof v==='string' && v.startsWith('=')?"'"+v:v;
const inputNote='* Required on every populated row. Blank edits preserve existing values. Clear requests removal of an optional value, subject to validation. Use lookup codes as text.';
const referenceNote='Reference values only. Enter data for import on Mapping Rules and Code Mappings.';
function layout(name,headers,description,widths,note=referenceNote){
  const sh=sheets[name],last=String.fromCharCode(64+headers.length);
  sh.showGridLines=false;
  sh.getRange(`A1:${last}504`).format={font:{name:'Arial',size:11,color:'#000000'},verticalAlignment:'center',numberFormat:'@',rowHeight:22};
  sh.mergeCells(`A1:${last}1`);sh.getRange('A1').values=[[name]];
  sh.getRange(`A1:${last}1`).format={fill:'#595959',font:{name:'Arial',size:14,bold:true,color:'#FFFFFF'},rowHeight:30};
  sh.mergeCells(`A2:${last}2`);sh.getRange('A2').values=[[description]];sh.getRange(`A2:${last}2`).format={wrapText:true,rowHeight:64};
  sh.mergeCells(`A3:${last}3`);sh.getRange('A3').values=[[note]];sh.getRange(`A3:${last}3`).format={wrapText:true,rowHeight:34};
  sh.getRange(`A4:${last}4`).values=[headers];sh.getRange(`A4:${last}4`).format={fill:'#D0D0D0',font:{name:'Arial',size:11,bold:true,color:'#000000'},wrapText:true,rowHeight:42};
  widths.forEach((width,i)=>sh.getRangeByIndexes(0,i,504,1).format.columnWidth=width);
  sh.freezePanes.freezeRows(4);
  return sh;
}
const ruleInstructions=installed.length
  ? 'For a new rule, repeat the same Name, Source Lookup Type and Default Card Expense Type on one row per Description Language. For an existing rule, select its language when changing Description. Leave both Description fields blank to keep existing text or omit new text.'
  : languageEvidence.sourceLookupType&&!languages.length
  ? 'There are no existing rules for '+languageEvidence.sourceLookupType+'. Request a workbook with the installed-language capture to create rules for this source.'
  : 'Enter one row per existing rule. For a Description change, select its existing language. Preflight checks that the change preserves every other language. Leave both Description fields blank to preserve existing text.';
layout('Mapping Rules',['Name*','Source Lookup Type*','Description','Description Language','Default Card Expense Type'],ruleInstructions,[34,38,58,25,32],inputNote);
layout('Code Mappings',['Name*','Source Lookup Type*','Source Lookup Code*','Card Expense Type'],'Enter one row per feed-code mapping. Use the same Name and Source Lookup Type as its rule. Select the source type before opening the dependent code list. Blank target on a new mapping leaves it unmapped. Blank target on an existing mapping preserves it.',[34,38,34,34],inputNote);
layout('Lookup Types',['Lookup Type','Meaning','Available Codes'],languageEvidence.sourceLookupType
  ? 'This workbook covers '+languageEvidence.sourceLookupType+'. Its lookup choices were verified in the selected environment.'
  : 'Codes and meanings come from the current Expenses lookups in the selected environment.',[38,70,24]);
layout('Source Codes',['Lookup Type','Lookup Code','Meaning'],'Enabled and effective codes grouped by source type. Keep leading zeros. Reference data is refreshed by the skill before a workbook is issued and again before candidate preparation.',[38,34,80]);
layout('Card Expense Types',['Mapping target code','Mapping target meaning','Default code','Default meaning'],'Code Mappings uses enabled card types. Mapping Rules uses the card types eligible for defaults in Fusion. Request a refreshed workbook after lookup changes.',[27,40,27,40]);
layout('Description Languages',['Name','Source Lookup Type','Existing rule language','New rule language'],installed.length
  ? 'For new rules, choose from the installed languages in the last column. Existing rules use the languages listed by rule name.'
  : 'Existing rules use the translation languages listed by rule name. New-rule language choices require a verified installed-language capture.',[34,38,25,25]);
const typeGrid=[], codeGrid=[['','','']], cards=languageEvidence.cardExpenseTypes.sort(byCode);
const defaults=languageEvidence.defaultCardExpenseTypes.sort(byCode);
for(const type of types){
  const rows=languageEvidence.sourceCodes[type.LookupType].sort(byCode);
  for(const r of rows)codeGrid.push([type.LookupType,r.LookupCode,r.Meaning||'']);
  if(!rows.length)codeGrid.push([type.LookupType,'','']);
  typeGrid.push([type.LookupType,type.Meaning||'',rows.length]);
}
function put(name,grid){
  if(grid.length)sheets[name].getRangeByIndexes(4,0,grid.length,grid[0].length).values=grid.map(row=>row.map(safe));
}
const cardGrid=Array.from({length:Math.max(cards.length,defaults.length)},(_,i)=>[
  cards[i]?.LookupCode??'',cards[i]?.Meaning??'',defaults[i]?.LookupCode??'',defaults[i]?.Meaning??'',
]);
put('Lookup Types',typeGrid);put('Source Codes',codeGrid);put('Card Expense Types',cardGrid);
const extraNames=(languageEvidence.existingRuleNames??[]).filter(name=>!namesToTypes.has(name));
const languageGrid=[['','',''],...languages.map(r=>[r.Name,r.SourceLookupType,r.Language]),
  ...extraNames.map(name=>[name,languageEvidence.sourceLookupType,''])];
put('Description Languages',languageGrid);
if(installed.length)sheets['Description Languages'].getRangeByIndexes(4,3,installed.length,1).values=installed.map(code=>[code]);
const typeLast=4+types.length,cardLast=4+cards.length,defaultLast=4+defaults.length;
if(!cards.length||!defaults.length)throw new Error('No eligible mapping targets or default card expense types');
const list=ref=>({rule:{type:'list',formula1:`INDIRECT("${ref}")`}});
for(const name of ['Mapping Rules','Code Mappings']){
  sheets[name].getRange('B5:B504').dataValidation=list(`'Lookup Types'!$A$5:$A$${typeLast}`);
  if(name==='Mapping Rules')sheets[name].getRange('E5:E504').dataValidation=list(`'Card Expense Types'!$C$5:$C$${defaultLast}`);
  else sheets[name].getRange('D5:D504').dataValidation=list(`'Card Expense Types'!$A$5:$A$${cardLast}`);
  sheets[name].tables.add(name==='Mapping Rules'?'A4:E504':'A4:D504',true,name==='Mapping Rules'?'MappingRulesInput':'CodeMappingsInput').style='TableStyleLight1';
}
const languageNameRange=`INDIRECT("'Description Languages'!$A$5:$A$${4+languageGrid.length}")`;
const installedRange=`'Description Languages'!$D$5:$D$${4+installed.length}`;
if(installed.length&&languageGrid.length===1){
  sheets['Mapping Rules'].getRange('D5:D504').dataValidation=list(installedRange);
}else{
  for(let row=5;row<=504;row++){
    const name=`SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($A${row},"~","~~"),"*","~*"),"?","~?")`;
    const position=`MATCH(${name},${languageNameRange},0)-1`;
    const count=`COUNTIF(${languageNameRange},${name})`;
    const existingList=`OFFSET(INDIRECT("'Description Languages'!$C$5"),IFERROR(${position},0),0,MAX(1,${count}),1)`;
    const formula1=installed.length?`IF(${count}>0,${existingList},INDIRECT("${installedRange}"))`:existingList;
    sheets['Mapping Rules'].getRange(`D${row}`).dataValidation={rule:{type:'list',formula1}};
  }
}
const sourceTypeRange=`INDIRECT("'Source Codes'!$A$5:$A$${4+codeGrid.length}")`;
for(let row=5;row<=504;row++)sheets['Code Mappings'].getRange(`C${row}`).dataValidation={rule:{type:'list',formula1:`OFFSET(INDIRECT("'Source Codes'!$B$5"),IFERROR(MATCH($B${row},${sourceTypeRange},0)-1,0),0,MAX(1,COUNTIF(${sourceTypeRange},$B${row})),1)`}};
if(modelPath){
  const model=JSON.parse(await fs.readFile(modelPath,'utf8'));
  for(const [name,keys] of Object.entries({'Mapping Rules':['Name','Source Lookup Type','Description','Description Language','Default Card Expense Type'],'Code Mappings':['Name','Source Lookup Type','Source Lookup Code','Card Expense Type']})){
    if(!Array.isArray(model[name]) || model[name].length>500)throw new Error('Correction model must use supported sheets and at most 500 rows per sheet');
    put(name,model[name].map(r=>keys.map(k=>r[k]??'')));
  }
}
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Mapping Rules'!A1:E4",include:'values,formulas',tableMaxRows:4,tableMaxCols:5,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'Formula error scan'})).ndjson);
const xlsx=await SpreadsheetFile.exportXlsx(wb);
const previews = [];
for(const name of Object.keys(sheets)){
  const blob=await wb.render({sheetName:name,range:name==='Mapping Rules'?'A1:E10':'A1:D10',scale:1.5,format:'png'});
  previews.push([name.replaceAll(' ','_')+'.png',new Uint8Array(await blob.arrayBuffer())]);
}
await publishWorkbookFiles(python, output, preview, xlsx.data, previews);
console.log(JSON.stringify({output,types:types.length,codes:codeGrid.length-1,cardTypes:cards.length}));
