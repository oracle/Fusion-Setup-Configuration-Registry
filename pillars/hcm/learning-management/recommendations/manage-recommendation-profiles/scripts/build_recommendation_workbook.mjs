// Canonical workbook renderer. Customer delivery uses recommendation_workbook_download.py.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {randomUUID} from 'node:crypto';
const args=process.argv.slice(2);
if(args.includes('--help')){
 console.log('Usage: build_recommendation_workbook.mjs TASK SCRATCH [--output new.xlsx] [--dry-run] [--preview] [--choices-json private.json --expected-origin https://host --expected-principal binding --product-date YYYY-MM-DD]');
 process.exit(0);
}
if(args.length<2)throw new Error('TASK and SCRATCH are required; use --help');
const [task,scratch]=args.slice(0,2).map(p=>path.resolve(p));
const options=new Map();
for(let i=2;i<args.length;i++){
 const key=args[i];
 if(options.has(key))throw new Error('Duplicate option');
 if(['--dry-run','--preview'].includes(key))options.set(key,true);
 else if(['--output','--choices-json','--expected-origin','--expected-principal','--product-date'].includes(key)&&args[i+1]&&!args[i+1].startsWith('--'))options.set(key,args[++i]);
 else throw new Error('Invalid option; use --help');
}
const layout=JSON.parse(await fs.readFile(path.join(task,'schemas/recommendation-workbook-layout.json'),'utf8'));
const choices=JSON.parse(await fs.readFile(path.join(task,'schemas/recommendation-workbook-choices.json'),'utf8'));
const targetFields={'Category':'ORA_WLF_RECOM_CATEGORY','Recommend as':'ORA_WLF_RECOM_ATTR_LOOKUP','Priority':'ORA_WLF_RECOM_PRIORITY'};
let observed=null;
if(options.has('--choices-json')){
 observed=JSON.parse(await fs.readFile(options.get('--choices-json'),'utf8'));
 const origin=options.get('--expected-origin'),principal=options.get('--expected-principal'),date=options.get('--product-date');
 const age=Date.now()-Date.parse(observed.observed_at);
 if(!origin||new URL(origin).protocol!=='https:'||new URL(origin).origin!==origin||!principal||!/^\d{4}-\d{2}-\d{2}$/.test(date||'')||new Date(date+'T00:00:00Z').toISOString().slice(0,10)!==date||observed.origin!==origin||observed.principal!==principal||observed.product_date!==date||!/(Z|[+-]\d{2}:\d{2})$/.test(observed.observed_at||'')||!Number.isFinite(age)||age<0||age>600000||typeof observed.source_reference!=='string'||!observed.source_reference.trim()||!observed.choices||Object.keys(observed.choices).sort().join('|')!==Object.keys(targetFields).sort().join('|'))throw new Error('Fresh complete target/principal/product-date-bound lookup evidence required');
 for(const [field,lookup] of Object.entries(targetFields)){
  const observation=observed.choices[field];
  if(observation?.lookup_type!==lookup||observation.complete!==true||!Array.isArray(observation.choices)||!observation.choices.length)throw new Error('Missing or incomplete lookup choices for '+field);
  const codes=new Set(),meanings=new Set();
  for(const row of observation.choices){
   if(typeof row.code!=='string'||!row.code.trim()||typeof row.meaning!=='string'||!row.meaning.trim()||row.meaning.length>250||/[\x00-\x1f]/.test(row.meaning)||/^[=+@-]/.test(row.meaning)||codes.has(row.code)||meanings.has(row.meaning))throw new Error('Ambiguous or unsafe lookup choice for '+field);
   codes.add(row.code);meanings.add(row.meaning);
  }
  choices[field]=observation.choices.map(row=>row.meaning);
 }
}else if(['--expected-origin','--expected-principal','--product-date'].some(key=>options.has(key)))throw new Error('Target binding requires --choices-json');
const output=path.resolve(options.get('--output')||path.join(scratch,'recommendation_profiles_template.xlsx'));
if(!output.endsWith('.xlsx'))throw new Error('Output must be .xlsx');
try{await fs.access(output);throw new Error('Output exists; choose a new path');}catch(e){if(e.code!=='ENOENT')throw e;}
const unresolved=observed?[]:Object.keys(targetFields);
if(options.has('--dry-run')){console.log(JSON.stringify({output,mode:observed?'target-specific':'generic',unresolved,lastInputRow:1000}));process.exit(0);}
const require=createRequire(path.join(scratch,'package.json'));
const {Workbook,SpreadsheetFile}=await import(require.resolve('@oai/artifact-tool'));
const wb = Workbook.create();
const names = ['Start here',...Object.keys(layout.sheets),'Field guide','Choices'];
const sheets = Object.fromEntries(names.map(name => [name,wb.worksheets.add(name)]));
const font = {name:'Arial',size:10,color:'#263544'};
for(const sheet of Object.values(sheets)){
  sheet.showGridLines=false;
  sheet.getRange('A1:N40').format.font=font;
  sheet.getRange('A1:N40').format.verticalAlignment='center';
  sheet.getRange('A1:N40').format.columnWidth=24;
  sheet.getRange('A1:N40').format.rowHeight=25;
  sheet.getRange('A2').values=[[sheet.name==='Start here'?'Learning recommendation inputs':sheet.name]];
  sheet.getRange('A2').format.font={...font,size:16,bold:true};
}
const start=sheets['Start here'];start.tabColor='#263F59';
start.getRange('A5:B14').values=[
 ['Step','What to enter'],
 ['1. Draft Profiles','Enter one row per profile. Keep Include = No while drafting. Profile key joins related rows.'],
 ['2. Link selections and audiences','Use the same Profile key on Selections and Audiences. Start with Selection purpose and Method.'],
 ['3. Complete only applicable fields','Use Matching rules only for supported gap/skills recommenders. Withdrawals are separate requests. See Field guide.'],
 ['4. Review intended requests','Resolve missing values, then set Include = Yes only on intended Profiles or Withdrawals rows. This is not approval to load.'],
 ['Required','Name, Type, Recommend as and explicit resources/audience. Specific profiles also need Category; current evidence can qualify applicable defaults.'],
 ['Optional','Leave absent Summary, Comments, Priority and Stop date blank. Do not enter values just to fill cells.'],
 ['Dates and identifiers','Use calendar dates; preserve identifiers as text. Start defaults to the stated operation date during assessment.'],
 ['Child inclusion','Selections, Audiences and Matching rules inherit Include from Profiles. They have no separate Include switch.'],
 ['Before loading','Dropdowns guide entry; pasted/manual values are checked independently. References, current choices and applicability require preparation.']
];
start.getRange('A5:B14').format.wrapText=true;start.getRange('A6:B14').format.rowHeight=52;
start.getRange('A5:A14').format.columnWidth=26;start.getRange('B5:B14').format.columnWidth=90;
start.getRange('A17:B20').values=[['Editing','Keep headers on row 5; start input on row 6. Columns may be reordered.'],['Extra detail','Explanation and Instructions columns are ignored. Unknown meaningful inputs need review.'],['Input rules','Use plain text identifiers, not formulas. No macros or external workbook links.'],['Current boundary','Local assessment is available. A supported route is required before live execution.']];
start.getRange('A5:B5').format={fill:'#263F59',font:{...font,color:'#FFFFFF',bold:true}};
const choiceRows=[];const listRanges={};
for(const [field,values] of Object.entries(choices)){
 const first=6+choiceRows.length;
 for(const value of values)choiceRows.push([field,value]);
 if(values.length)listRanges[field]=`'Choices'!$B$${first}:$B$${5+choiceRows.length}`;
}
// A blank-cell range gives non-recommender rows an empty Choice list.
const emptyRange="'Choices'!$Z$1:$Z$1";
const literalRange=range=>`INDIRECT("${range}")`;
const choiceFormula=`INDIRECT(IF($B6="Resource recommender","${listRanges['Resource recommender']}",IF($B6="Objective recommender","${listRanges['Objective recommender']}",IF($B6="Work-system recommender","${listRanges['Work-system recommender']}","${emptyRange}"))))`;
const examples={
 Profiles:[{profileKey:'EXAMPLE_P1',include:'No',name:'Example specific profile',type:'specific',category:'',recommendAs:'',processingRule:'One time'},
           {profileKey:'EXAMPLE_P2',include:'No',name:'Example automatic resources',type:'resources',processingRule:'One time'},
           {profileKey:'EXAMPLE_P3',include:'No',name:'Example objectives',type:'objectives',processingRule:'One time'}],
 Selections:[{profileKey:'EXAMPLE_P1',kind:'Specific resource',resourceType:'Learning Items',reference:'Replace with existing item reference'},
             {profileKey:'EXAMPLE_P2',kind:'Automatic resource scope',resourceType:'Learning Items'},
             {profileKey:'EXAMPLE_P2',kind:'Resource recommender',choice:'Current role gaps'},
             {profileKey:'EXAMPLE_P3',kind:'Objective recommender',choice:'Career role recommendations'}],
 Audiences:['EXAMPLE_P1','EXAMPLE_P2','EXAMPLE_P3'].map(profileKey=>({profileKey,method:'User group',reference:'Replace with existing group reference'})),
 'Matching rules':[{profileKey:'EXAMPLE_P2'}],
 Withdrawals:[{requestKey:'EXAMPLE_W1',include:'No',reference:'Existing recommendation reference',reason:''}]
};
for(const [name,fields] of Object.entries(layout.sheets)){
 const sheet=sheets[name],headers=Object.keys(fields),n=headers.length;
 const instructions={
 Profiles:'Draft with Include = No. Set Yes only for intended profiles after preparation. Recipient notes are not available for upload.',
 Selections:'Choose Selection purpose first. Linked rows inherit Include from Profiles; clear old Choice when changing purpose.',
 Audiences:'Choose Method first. Advanced fields apply only to the named list methods. Rows inherit Include from Profiles.',
 'Matching rules':'Only applicable gap/skills switches may be Yes or No. Leave inapplicable switches blank, even instead of No. Include is inherited from Profiles.',
 Withdrawals:'Independent requests: choose Include here. Exact recommendation, current status and a valid reason require qualification.'
 };
 sheet.getRange('A3').values=[[instructions[name]]];
 sheet.getRange('A3').format.font={...font,color:'#665429',italic:true};
 sheet.getRangeByIndexes(4,0,1,n).values=[headers];
 const hdr=sheet.getRangeByIndexes(4,0,1,n);hdr.format={fill:'#263F59',font:{...font,color:'#FFFFFF',bold:true},wrapText:true,rowHeight:38,horizontalAlignment:'center'};
 const values=examples[name].map(row=>Object.values(fields).map(f=>row[f]??null));
 sheet.getRangeByIndexes(5,0,values.length,n).values=values;
 sheet.getRangeByIndexes(5,0,995,n).format.fill='#FFF9E9';
 sheet.getRangeByIndexes(5,0,995,n).setNumberFormat('@');
 sheet.freezePanes.freezeRows(5);sheet.freezePanes.freezeColumns(1);
 for(const [i,h] of headers.entries()){
   const range=sheet.getRangeByIndexes(5,i,995,1);
   if(h==='Start date'||h==='Stop date')range.setNumberFormat('yyyy-mm-dd');
   if(listRanges[h]){sheet.getRangeByIndexes(4,i,1,1).format.fill='#285B4B';range.dataValidation={rule:{type:'list',formula1:literalRange(listRanges[h])},errorAlert:{style:'stop',title:'Choose a supported value',message:'Select a listed value; current applicability is checked during preparation.'}};}
   if(name==='Selections'&&h==='Choice')range.dataValidation={rule:{type:'list',formula1:choiceFormula},errorAlert:{style:'stop',title:'Choose for this purpose',message:'Choose a recommender for the selected purpose. Clear Choice when changing purpose.'}};
   if(name==='Audiences'&&h==='Person-list handling')range.dataValidation={rule:{type:'list',formula1:`INDIRECT(IF(OR($B6="Person number list",$B6="Person email list"),"${listRanges[h]}","${emptyRange}"))`},errorAlert:{style:'stop',title:'Person lists only',message:'Use this field only for Person number list or Person email list. Clear it when changing Method.'}};
   if(name==='Audiences'&&h==='Saved-list verification')range.dataValidation={rule:{type:'list',formula1:`INDIRECT(IF($B6="Worker assignment filtered list","${listRanges[h]}","${emptyRange}"))`},errorAlert:{style:'stop',title:'Saved worker lists only',message:'Use this field only for Worker assignment filtered list. Blank keeps verified-member checks.'}};
   if(name==='Profiles'&&fields[h]==='notes'){
    sheet.getRangeByIndexes(4,i,1,1).format.fill='#666666';range.format.fill='#EEEEEE';
    range.dataValidation={allowBlank:true,rule:{type:'list',formula1:literalRange(emptyRange)},errorAlert:{style:'stop',title:'Recipient notes unavailable',message:'Leave this column blank. Recipient notes are preserved for review but block the current upload mapping.'}};
   }
   if(name==='Matching rules'&&i>0)range.dataValidation={rule:{type:'list',formula1:literalRange(listRanges.Matching)}};
   if(['Name','Reference','Recommendation reference','Choice','Comments','Summary','Recipient notes (not available for upload)'].includes(h))sheet.getRangeByIndexes(0,i,30,1).format.columnWidth=44;
 }
}
const guide=sheets['Field guide'];
const guideRows=[
 ['Field or rule','When / treatment','What to enter or leave blank'],
 ['Profile key / Request key','Required','Local unique text keys. Reuse Profile key on child rows; never substitute a generated Fusion profile number.'],
 ['Include','Profiles / Withdrawals only','Only Yes selects a request. Blank and No exclude it. Children inherit the parent choice. Selection is not load approval.'],
 ['Name / Type','Required','specific = existing resources; resources = automatic learning resources; objectives = career/skill/work-system recommendations.'],
 ['Recommend as','Required or proven default','Choose current target attribution. No Self attribution is assumed. Generic copies require preparation or current target choices.'],
 ['Category','Specific resources only','Choose a qualified category/resource pairing. Leave Category blank for resources/objectives: their categories derive from selections.'],
 ['Processing rule','Required or proven default','One time or Recurring. No schedule is created implicitly.'],
 ['Start / Stop date','Calendar dates','Current/future start; optional stop on/after start. Blank Start uses the stated operation date during assessment.'],
 ['Summary / Comments / Priority','Optional','Leave absent values blank. Comments are administrator comments; Priority omission retains the applicable qualified default.'],
 ['Recipient notes (not available for upload)','Unavailable for current upload','Leave this grey column blank. Supplied legacy notes are preserved for review but block the current mapper. Never substitute Comments.'],
 ['Selection purpose','Choose first on Selections','Specific resource: Resource type + Reference. Automatic resource scope: Resource type only. Recommender purposes: Choice only. Clear old Choice when changing purpose.'],
 ['Resource type','Depends on profile Type','specific supports Learning Items or Career Roles with its matching category. resources supports Learning Items, Learning Topics, Journeys or Official Communities. All combinations still require qualification.'],
 ['Audience Method','Depends on profile Type','specific accepts the supported person/list and organizational methods. resources excludes Person and typed person lists. objectives uses User group, or the separately qualified career-role Job path only.'],
 ['Reference','Existing object or exact file','Examples: an existing course name, existing group name, or file:roster.xlsx. Resolve exact identity during preparation; do not create prerequisites.'],
 ['Person-list handling','Typed person lists only','For Person number list / Person email list: Keep as file requires an exact file: reference; Expand to individual people resolves each entry. Leave blank for other methods. File inputs require an explicit handling choice.'],
 ['Saved-list verification','Worker assignment filtered list only','Use saved-list checks retains the native saved-list qualification path; Verify list members uses strict member evidence. Blank retains strict behavior. Neither skips authorization/eligibility checks.'],
 ['Changing audience Method','Conditional advanced fields','Clear an old handling/verification value when changing Method. Do not fill both fields together. Pasted values are checked by the parser.'],
 ['Matching: current/career role gaps','All six switches applicable','Current role gaps / Career of interest gaps can use all six matching switches. For an applicable switch, blank requests a qualified default; No is explicit.'],
 ['Matching: developing/assigned skills','Only three switches applicable','Skills being developed / Manager-assigned skills: use Curated outcomes, Search resource catalog and Skill synonyms only. Leave all three role-specific switches blank.'],
 ['Matching: popularity / trending','Leave all matching fields blank','Even No is an explicit inapplicable setting. Do not use an all-No row as a universal default.'],
 ['Matching: specific / objectives','No matching inputs','Leave Matching rules empty for these profiles. In mixed recommender profiles, switches apply only to eligible gap/skills selections.'],
 ['Matching: resource restrictions','Current qualification required','Learning Topics / Official Communities do not generally qualify Curated outcomes = Yes or catalog search = Yes; the separately qualified Skills being developed case is narrower. Skills features/defaults still require current evidence.'],
 ['Example: automatic gap profile','Guide only; not an input row','Type resources; Selections contains Automatic resource scope + Learning Items, then Resource recommender + Current role gaps. Complete only the applicable matching choices.'],
 ['Example: popular learning','Guide only; not an input row','Type resources; use Automatic resource scope + Learning Items and Resource recommender + Popular in current role. Leave matching switches blank.'],
 ['Example: person-list file','Guide only; not an input row','For a specific profile: Method Person number list; Reference file:roster.xlsx; Person-list handling Keep as file. Resolve entries and attachment qualification before execution.'],
 ['Withdrawal reason','Independent withdrawal request','Supply exact recommendation reference and currently valid reason. Only qualified protected New/Read withdrawal is covered; current state/reason policy is checked before execution.'],
 ['Withdrawal comments','Optional','Leave blank or provide exact comments. Current reason policy can require comments; keep them separate from profile comments.'],
 ['Dropdown range / pasted values','Rows 6–1000','Copy validation to later rows if needed. Excel may keep old values when a list changes; the parser checks all supplied values independently.']
];
guide.getRangeByIndexes(4,0,guideRows.length,3).values=guideRows;
guide.getRange(`A5:A${4+guideRows.length}`).format.columnWidth=38;guide.getRange(`B5:B${4+guideRows.length}`).format.columnWidth=32;guide.getRange(`C5:C${4+guideRows.length}`).format.columnWidth=100;
guide.getRange(`A6:C${4+guideRows.length}`).format.wrapText=true;guide.getRange(`A6:C${4+guideRows.length}`).format.rowHeight=65;

const choice=sheets.Choices;choice.getRange('A5:B5').values=[['Field','Known local choices']];choice.getRangeByIndexes(5,0,choiceRows.length,2).values=choiceRows;
choice.getRange('A1:A60').format.columnWidth=30;choice.getRange('B1:B60').format.columnWidth=88;
choice.getRange('A1:B60').format.font=font;choice.getRange('A1:B60').format.rowHeight=25;
choice.getRange('A3').values=[['These choices describe input options. Actual feature and service availability must be confirmed.']];
for(const sheet of [guide,choice]){sheet.getRangeByIndexes(4,0,1,sheet===guide?3:2).format={fill:'#263F59',font:{...font,color:'#FFFFFF',bold:true}};sheet.freezePanes.freezeRows(5)}
start.getRange('A22:B24').values=[
 ['Choice status',observed?'Target-specific choices captured; revalidate before loading.':'Generic copy: Category, Recommend as and Priority have no target choices. Leave unresolved cells blank and request an environment-specific copy.'],
 ['Selection purpose','Specific resource: Resource type + Reference. Automatic resource scope: Resource type only. Recommender purposes: Choice only. Clear Choice when changing purpose. Legacy Kind / Resource type remain readable.'],
 ['Dropdown range','Dropdowns cover rows 6–1000. Beyond row 1000 copy validation from a matching input row; all rows are independently validated before loading.']
];
start.getRange('A22:B24').format.wrapText=true;start.getRange('A22:B24').format.rowHeight=65;
sheets.Selections.getRange('B:B').format.columnWidth=34;
for(const name of Object.keys(layout.sheets)){
 sheets[name].getRange('A3').format.font={...font,color:'#665429',italic:true};
}
sheets.Audiences.getRange('D:E').format.columnWidth=34;
sheets.Profiles.getRange('M5').format.wrapText=true;sheets.Profiles.getRange('A5:M5').format.rowHeight=64;
start.getRange('A26:B30').values=[['Legend','Meaning'],['Required','Complete before preparation, or supply a proven applicable default.'],['Conditional','Use only for the profile type or method stated in Field guide.'],['Optional','Leave blank when not requested; do not invent values.'],['Not available for upload','Grey recipient-notes column must remain blank for current mapped requests.']];
start.getRange('A26:B30').format.wrapText=true;start.getRange('A26:B30').format.rowHeight=36;
start.getRange('A32:B35').values=[['Before review','Check your intended requests'],['Keys / Include','Unique meaningful keys; only intended parent/withdrawal rows marked Yes.'],['Values / references','Required attribution/category supplied; references exact; advanced audience fields applicable.'],['Matching / notes','Only eligible matching fields completed; unavailable recipient notes blank.']];
start.getRange('A32:B35').format.wrapText=true;start.getRange('A32:B35').format.rowHeight=48;
start.getRange('A26:B26').format.fill='#263F59';start.getRange('A26:B26').format.font={...font,color:'#FFFFFF',bold:true};
choice.getRange('A3').values=[[observed?'Current target lookup meanings plus supported local options; applicability is rechecked before load.':'Supported local options only. Target-dependent Category, Recommend as and Priority require a current environment-specific copy.']];
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Profiles'!A5:H8",include:'values,formulas',tableMaxRows:4,tableMaxCols:8,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
await fs.mkdir(path.dirname(output),{recursive:true});
if(options.has('--preview')){
for(const name of names){
 const range=name==='Profiles'?'A1:H10':name==='Field guide'?'A1:C18':name==='Choices'?'A1:B25':name==='Start here'?'A1:B20':name==='Matching rules'?'A1:G10':name==='Selections'?'A1:E11':name==='Withdrawals'?'A1:E10':'A1:E10';
 const preview=await wb.render({sheetName:name,range,scale:1,format:'png'});
 await fs.writeFile(path.join(scratch,name.replaceAll(' ','-')+'.png'),new Uint8Array(await preview.arrayBuffer()));
}
for(const [sheetName,range,label] of [['Start here','A22:B35','Start-here-checklist'],['Field guide',`A19:C${4+guideRows.length}`,'Field-guide-advanced']]){
 const png=await wb.render({sheetName,range,scale:1,format:'png'});await fs.writeFile(path.join(scratch,label+'.png'),new Uint8Array(await png.arrayBuffer()));
}
const extra=await wb.render({sheetName:'Profiles',range:'I4:M10',scale:1,format:'png'});
await fs.writeFile(path.join(scratch,'Profiles-options.png'),new Uint8Array(await extra.arrayBuffer()));
const tail=await wb.render({sheetName:'Choices',range:`A26:B${5+choiceRows.length}`,scale:1,format:'png'});
await fs.writeFile(path.join(scratch,'Choices-more.png'),new Uint8Array(await tail.arrayBuffer()));
}
// Stage the export, then publish without replacing a concurrent/existing file.
const staged=path.join(path.dirname(output),`.recommendation-${randomUUID()}.xlsx`);
try{
 await (await SpreadsheetFile.exportXlsx(wb)).save(staged);
 await fs.link(staged,output);
}finally{
 await fs.unlink(staged).catch(e=>{if(e.code!=='ENOENT')throw e});
 await fs.unlink(staged+'.inspect.ndjson').catch(e=>{if(e.code!=='ENOENT')throw e});
}
console.log(JSON.stringify({output,sheets:names.length,examplesSelected:0}));
