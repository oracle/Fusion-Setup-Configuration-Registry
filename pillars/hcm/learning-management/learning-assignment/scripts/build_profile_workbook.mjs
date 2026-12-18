#!/usr/bin/env node
// Local business input template; no Fusion calls, payloads or approvals.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const args=process.argv.slice(2);
if(args.includes('--help')){
 console.log('Usage: build_profile_workbook.mjs --output <new.xlsx> [--preview-dir <directory>] [--dry-run]\nOptional current choices: --choices-json <private.json> --expected-origin <https-origin> --expected-principal <binding> --product-date YYYY-MM-DD\nChoice file: {origin,principal,product_date,observed_at,choices:{assignAs:{complete:true,choices:[{code,meaning}]},...}}. Use only fresh declared owner observations. Never commit target-specific copies.');process.exit(0);
}
const value=flag=>args.includes(flag)?args[args.indexOf(flag)+1]:null;
const destination=value('--output');
if(!destination || !destination.endsWith('.xlsx'))throw new Error('A new .xlsx output path is required');
const base=path.dirname(fileURLToPath(import.meta.url));
const schema=JSON.parse(await fs.readFile(path.join(base,'../references/profile-workbook-schema.json'),'utf8'));
try{await fs.access(destination);throw new Error('Output exists; choose a new path');}catch(e){if(e.code!=='ENOENT')throw e;}
let observed=null;
if(value('--choices-json')){
 observed=JSON.parse(await fs.readFile(value('--choices-json'),'utf8'));
 const origin=value('--expected-origin'),principal=value('--expected-principal'),productDate=value('--product-date');
 const age=Date.now()-Date.parse(observed.observed_at);
 if(!origin || !principal || !productDate || new URL(origin).protocol!=='https:' || new URL(origin).origin!==origin || observed.origin!==origin || observed.principal!==principal || observed.product_date!==productDate || !/^\d{4}-\d{2}-\d{2}$/.test(productDate) || !/(Z|[+-]\d{2}:\d{2})$/.test(observed.observed_at||'') || !Number.isFinite(age) || age<0 || age>600000 || !observed.choices || typeof observed.choices!=='object')throw new Error('Fresh target/principal/product-date-bound choices are required');
 const allowed=new Set(Object.values(schema.target_choice_fields));
 for(const [field,observation] of Object.entries(observed.choices)){
  const codes=new Set(),meanings=new Set();
  if(!allowed.has(field) || observation.complete!==true || !Array.isArray(observation.choices) || !observation.choices.length)throw new Error('Unknown, empty or incomplete choice observation');
  for(const row of observation.choices){
   if(typeof row.code!=='string'||!row.code.trim()||typeof row.meaning!=='string'||!row.meaning.trim()||row.meaning.length>250||/[\x00-\x1f]/.test(row.meaning)||codes.has(row.code)||meanings.has(row.meaning))throw new Error('Ambiguous or malformed choice observation');
   codes.add(row.code);meanings.add(row.meaning);
  }
 }
}
if(args.includes('--dry-run')){console.log(JSON.stringify({operation:'create_local_template',version:schema.version,sheets:['Instructions',...Object.keys(schema.sheets),'Field Guide','Choices'],target_choices:!!observed,destination}));process.exit(0);}
const {Workbook,SpreadsheetFile}=await import(new URL('../../learning-management-common/scripts/learning_spreadsheet.cjs', import.meta.url).href);
const wb=Workbook.create();
const col=n=>{let s='';for(;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s;};
const lastRow=1000;
const guide=wb.worksheets.add('Instructions');
const guidance=[
 ['Learning Assignment Profiles',`Bulk assignment intake. Version ${schema.version}`],
 ['Start here','Complete Profiles and Audience. Use one Profiles row per profile and the same Profile Reference on related sheets.'],
 ['Required and optional','Name, existing learning and audience are required. Required assignments need a complete due rule or a verified default. Blank optional fields use verified defaults or a follow-up question.'],
 ['Selections','Green headers have dropdown choices. Click a cell and use its arrow. Pale yellow cells are for your entries. Lists cover rows 2–1000. Field Guide explains each field; Choices lists the available values.'],
 ['Assign As','Select a displayed owner in a target-specific copy. In this reusable blank copy, leave it blank for selection during preparation. Assign As is not Evaluate As.'],
 ['Dates and identifiers','Use ISO dates or Excel date cells. Keep person/item numbers and Profile Reference as text, including leading zeros.'],
 ['Deadline','On Processing, select the Initial Due Rule, then a date OR a positive quantity and unit. Required Events need a specific date. Voluntary assignments have no due rule. Written rules are also accepted.'],
 ['Continuous only','Events use Once only and have no qualified renewal route. Other learning can use Continuous: New Assignee Due Rule applies to Required Continuous. Stop Date and keep/withdraw policy apply to Continuous.'],
 ['Mixed audience example','Profiles: SAFETY-1 | CRS-DEMO-101 | Course | Safety 2027. Audience: SAFETY-1 | Direct reports | manager work email | Work email | Reports only. Add another Audience row with SAFETY-1 for a second hierarchy or file.'],
 ['Manager inclusion','Choose Reports only or Manager and reports on each hierarchy row. This is not a global exclusion: a manager may also qualify through another selected hierarchy.'],
 ['Person-list attachments','Reference names the attached roster file. Specify identifier kind and, for multi-sheet/multi-column files, Roster Sheet and Identifier Column. No entries are silently dropped.'],
 ['Audience choices','Individual, Person-list file, Direct reports, Full reporting hierarchy, existing User group, Worker assignment filtered list and Learning assignments filtered list retain their current checks. Analysis report criteria: enter an exact name or full catalog path, with Identifier Kind = Report name or Report path. Paths must match the configured folder. Learner counts are not verified in advance.'],
 ['Optional advanced rules','Use Renewal and Validity only when needed; Field Guide explains conditional inputs. Natural-language rules remain available. Conflicting choices require clarification.'],
 ['Processing frequency','For Continuous, select a current frequency or leave blank for the validated Default. Once and Events have no frequency. Evaluate As accepts a person reference or defaults to the verified logged-in user, with eligibility checked before loading. Frequency does not specify an exact run time.'],
 ['Bulk execution','The skill may split profiles into several loads and wait for earlier learner processing. One final profile-search index refresh covers all verified profiles in the approved workbook, including repeated learning items.'],
 ['Review before creation','This workbook never submits to Fusion. The skill verifies identities and current lookup meanings, shows the proposed profiles and obtains Core approval.'],
 ['Reference sheets','Field Guide and Choices are guidance only, never assignment requests or authorization. Examples appear here only; data sheets start empty.'],
 ['Earlier completions','On Validity, use Earlier Completion Expires when reassigning learning. Choose when the old completion stops being valid. Omit this field for Don\'t reassign.'],
 ['Current lookup values','This reusable workbook contains supported business choices. Assign As and Processing Frequency need current values from the chosen environment. Leave them blank for selection during preparation, or request an environment-specific copy. All selections are checked again before loading.'],
 ['Sources','FSCR Learning Assignment workflow; Learning Assignment Profiles requirements LAP-01–08; completion-policy contracts.']
];
guide.getRange(`A1:B${guidance.length}`).values=guidance;
guide.getRange(`A1:B${guidance.length}`).format={font:{name:'Arial',size:11},wrapText:true,verticalAlignment:'center',rowHeight:60};
guide.getRange('A:A').format.columnWidth=29;guide.getRange('B:B').format.columnWidth=105;guide.getRange('A1:B1').format={fill:'#23384D',font:{name:'Arial',size:14,bold:true,color:'#FFFFFF'}};guide.getRange('A9:B9').format.rowHeight=85;guide.getRange('A12:B12').format.rowHeight=90;guide.showGridLines=false;
const sheets={};for(const name of [...Object.keys(schema.sheets),'Field Guide','Choices'])sheets[name]=wb.worksheets.add(name);
const guideRows=[['Sheet','Field','When to complete / how to choose']];
for(const [name,headers] of Object.entries(schema.sheets))for(const field of headers)guideRows.push([name,field,schema.field_notes[field]]);
const fg=sheets['Field Guide'];fg.getRange(`A1:C${guideRows.length}`).values=guideRows;fg.getRange(`A1:C${guideRows.length}`).format={font:{name:'Arial',size:11},wrapText:true,verticalAlignment:'center',rowHeight:62};fg.getRange('A:A').format.columnWidth=18;fg.getRange('B:B').format.columnWidth=32;fg.getRange('C:C').format.columnWidth=100;
for(const [index,row] of guideRows.entries())if(['Selection Method','Reference'].includes(row[1]))fg.getRange(`A${index+1}:C${index+1}`).format.rowHeight=100;
const choiceRows=[['Field','Selection','Choice source']];const listRanges={};
for(const field of new Set([...Object.keys(schema.choices),...Object.keys(schema.target_choice_fields)])){
 const native=schema.target_choice_fields[field];const observation=observed?.choices[native];
 const aliases=schema.target_meaning_aliases[field]||{};
 const codeLabels=schema.target_code_labels?.[field]||{};
 let options=observation?observation.choices.map(x=>codeLabels[x.code]||aliases[x.meaning]||x.meaning):(schema.choices[field]||[]);
 // Once/Continuous and due modes remain intersected with the released matrix.
 if(observation&&schema.choices[field])options=options.filter(x=>schema.choices[field].includes(x));
 if(observation&&!options.length)throw new Error('Current choices do not match the released business options');
 if(new Set(options).size!==options.length)throw new Error('Current choices map to ambiguous business labels');
 const first=choiceRows.length+1;
 for(const option of options)choiceRows.push([field,option,['Analysis report criteria','Report name','Report path'].includes(option)?'Existing analysis in the configured folder; verify exact identity before load; advance learner count unverified':observation?`Current lookup mapped to a supported business choice. Observed ${observed.observed_at}; revalidate before load`:'Supported business choice. See Field Guide for applicability; current target is checked before load.']);
 if(options.length)listRanges[field]=`'Choices'!$B$${first}:$B$${choiceRows.length}`;
 else choiceRows.push([field,'','Choose during preparation, or request a copy with current environment values. No environment lookup has been captured in this copy.']);
}
const cs=sheets.Choices;cs.getRange(`A1:C${choiceRows.length}`).values=choiceRows;cs.getRange(`A1:C${choiceRows.length}`).format={font:{name:'Arial',size:11},wrapText:true,verticalAlignment:'center',rowHeight:42};cs.getRange('A:A').format.columnWidth=29;cs.getRange('B:B').format.columnWidth=48;cs.getRange('C:C').format.columnWidth=86;
for(const [name,headers] of Object.entries(schema.sheets)){
 const s=sheets[name],last=col(headers.length);s.getRange(`A1:${last}1`).values=[headers];
 s.getRange(`A1:${last}20`).format={font:{name:'Arial',size:11},columnWidth:27,rowHeight:27,verticalAlignment:'center'};
 s.getRange(`A2:${last}20`).format.fill='#FFF7DF';s.getRange(`A2:${last}${lastRow}`).setNumberFormat('@');
 for(let i=0;i<headers.length;i++){
  const field=headers[i],range=s.getRange(`${col(i+1)}2:${col(i+1)}${lastRow}`);
  if(field==='Profile Reference'&&name!=='Profiles')range.dataValidation={rule:{type:'list',formula1:`'Profiles'!$A$2:$A$${lastRow}`}};
  else if(listRanges[field])range.dataValidation={rule:{type:'list',formula1:listRanges[field]},errorAlert:{style:'stop',title:'Choose a supported value',message:'Select a value from the list. Use Rules in Natural Language for other requirements.'}};
  if(schema.date_fields.includes(field))range.setNumberFormat('yyyy-mm-dd');
  if(schema.integer_fields.includes(field)){range.setNumberFormat('0');range.dataValidation={rule:{type:'whole',operator:'between',formula1:1,formula2:field.includes('Day')&&!field.includes('Minimum')?31:9999},errorAlert:{style:'stop',title:'Enter a whole number',message:'Enter a positive whole number. The skill checks the complete rule and unit-specific bounds.'}};}
 }
 if(name==='Profiles')s.getRange('B:D').format.columnWidth=34;
}
for(const [name,s] of Object.entries(sheets)){
 const last=name==='Field Guide'||name==='Choices'?'C':col(schema.sheets[name].length);
 s.getRange(`A1:${last}1`).format={fill:'#23384D',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:58,horizontalAlignment:'center',verticalAlignment:'center'};
 s.freezePanes.freezeRows(1);s.showGridLines=false;
 if(schema.sheets[name]){
  s.freezePanes.freezeColumns(1);
  schema.sheets[name].forEach((field,i)=>{
   if(listRanges[field] || field==='Profile Reference'&&name!=='Profiles')
    s.getRange(`${col(i+1)}1`).format.fill='#285B4B';
  });
 }
}
wb.recalculate();
console.log((await wb.inspect({kind:'sheet',include:'id,name',maxChars:1800})).ndjson);
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:20},maxChars:1000});console.log(errors.ndjson);
if(value('--preview-dir')){
 const out=value('--preview-dir');await fs.mkdir(out,{recursive:true});
 for(const [name,range] of [['Instructions','A1:B9'],['Instructions','A10:B17'],['Instructions',`A18:B${guidance.length}`],...Object.entries(schema.sheets).flatMap(([n,h])=>h.length>9?[[n,'A1:H5'],[n,`I1:${col(h.length)}5`]]:[[n,`A1:${col(h.length)}5`]]),['Field Guide','A1:C9'],['Field Guide',`A${guideRows.length-6}:C${guideRows.length}`],['Choices','A1:C10'],['Choices',`A${choiceRows.length-12}:C${choiceRows.length}`]]){
  const preview=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(path.join(out,`${name.toLowerCase().replaceAll(' ','-')}-${range.replace(':','-')}.png`),new Uint8Array(await preview.arrayBuffer()));
 }
}
await fs.mkdir(path.dirname(destination),{recursive:true});await(await SpreadsheetFile.exportXlsx(wb)).save(destination);
console.log(JSON.stringify({status:'created',version:schema.version,target_choices:!!observed,destination}));
