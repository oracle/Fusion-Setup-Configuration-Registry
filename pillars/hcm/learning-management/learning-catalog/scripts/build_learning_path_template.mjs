#!/usr/bin/env node
// Build one Learning Path creation and changes workbook; preserve supplied creation tabs.
import fs from 'node:fs/promises';
import path from 'node:path';
const rawArgs = process.argv.slice(2);
const dryRun = rawArgs.includes('--dry-run');
const args = rawArgs.filter(arg => arg !== '--dry-run');
if (args.includes('--help')) {
  console.log('Usage: node build_learning_path_template.mjs --output FILE.xlsx [--input CREATION.xlsx | --refresh-audiences TEMPLATE.xlsx | --reorder-audiences TEMPLATE.xlsx | --refresh-activity-types TEMPLATE.xlsx] [--preview-dir DIR] [--dry-run]');
  process.exit(0);
}
const opts = new Map();
for (let i=0; i<args.length; i+=2) {
  if (!['--output','--input','--refresh-audiences','--reorder-audiences','--refresh-activity-types','--preview-dir'].includes(args[i]) || !args[i+1] || opts.has(args[i])) throw Error('Invalid arguments; use --help.');
  opts.set(args[i],args[i+1]);
}
if (!opts.get('--output')?.endsWith('.xlsx')) throw Error('Provide --output FILE.xlsx.');
const out=path.resolve(opts.get('--output'));
try { await fs.access(out); throw Error('Output exists; choose a new path.'); } catch(e) { if(e.code!=='ENOENT') throw e; }
if(['--input','--refresh-audiences','--reorder-audiences','--refresh-activity-types'].filter(k=>opts.has(k)).length>1) throw Error('Choose one input mode.');
const source=opts.get('--input') || opts.get('--refresh-audiences') || opts.get('--reorder-audiences') || opts.get('--refresh-activity-types');
if(source) await fs.access(source);
if(dryRun) {
 console.log(JSON.stringify({output:out,source:source || null,status:'dry_run',audiences:'optional Person or User Group selections; no Fusion calls or files written'}));
 process.exit(0);
}
const { FileBlob, SpreadsheetFile, Workbook } = await import('../../learning-management-common/scripts/learning_spreadsheet.cjs');
const wb=source ? await SpreadsheetFile.importXlsx(await FileBlob.load(source)) : Workbook.create();
if (opts.has('--refresh-activity-types')) {
 if(opts.has('--preview-dir')) {
  const dir=opts.get('--preview-dir');await fs.mkdir(dir,{recursive:true});
  await fs.writeFile(path.join(dir,'Instructions-before.png'),new Uint8Array(await (await wb.render({sheetName:'Instructions',range:'A4:B4',scale:1,format:'png'})).arrayBuffer()));
 }
 for (const [name,col,header] of [['Activities','C','Learning Item Type'],['Changes','G','Activity Type']]) {
  const sheet=wb.worksheets.getItem(name);
  if(sheet.getRange(`${col}1`).values[0][0]!==header) throw Error('Unexpected activity type header.');
  sheet.getRange(`${col}2:${col}101`).dataValidation={rule:{type:'list',values:['Course','Self-Paced','Event']},errorAlert:{style:'stop',title:'Choose an option',message:'Select a supported value.'}};
 }
 const sheet=wb.worksheets.getItem('Instructions');
 const rows=sheet.getUsedRange().values;
 for(let i=0;i<rows.length;i++) {
  const value=rows[i][1];
  if(typeof value==='string' && value.includes('Course or Self-Paced')) sheet.getRange(`B${i+1}`).values=[[value.replaceAll('Course or Self-Paced','Course, Self-Paced or Event')]];
 }
 wb.recalculate();
 console.log((await wb.inspect({kind:'table',range:'Instructions!A4:B4',include:'values',tableMaxRows:1,tableMaxCols:2,maxChars:800})).ndjson);
 await fs.mkdir(path.dirname(out),{recursive:true});
 await (await SpreadsheetFile.exportXlsx(wb)).save(out);
 await fs.rm(`${out}.inspect.ndjson`,{force:true});
 if(opts.has('--preview-dir')) {
  const dir=opts.get('--preview-dir');await fs.mkdir(dir,{recursive:true});
  for(const [name,range] of [['Activities','A1:H3'],['Instructions','A4:B4']]) await fs.writeFile(path.join(dir,`${name}.png`),new Uint8Array(await (await wb.render({sheetName:name,range,scale:1,format:'png'})).arrayBuffer()));
 }
 console.log(JSON.stringify({output:out,status:'activity_types_updated'}));process.exit(0);
}
if (opts.has('--input')) {
  for (const name of ['Changes', 'Change Instructions', 'Change Examples']) {
    let existing;
    try { existing=wb.worksheets.getItem(name); } catch { existing=null; }
    if(existing) throw Error(`Input already contains ${name}; use its existing Changes tab.`);
  }
}
const creationHeaders = {
 Path: ['Path Key','Title','Description','Visibility','Status','Audience Type','User Group Name','User Group Number','Person Name','Person Number','Person Email'],
 Sections: ['Path Key','Section Key','Section Title','Order','Completion','When Learner Can Access'],
 Activities: ['Path Key','Activity Key','Learning Item Type','Learning Item','In Section','After','Completion','When Learner Can Access']
};
function reorderAudienceColumns(sheet, headerRow, lastRow) {
 const headers=sheet.getRange(`A${headerRow}:K${headerRow}`).values[0];
 if(JSON.stringify(headers.slice(0,5))!==JSON.stringify(creationHeaders.Path.slice(0,5))) throw Error('Unexpected Path headers.');
 if(!headers.includes('User Group Name') || !headers.includes('User Group Number')) throw Error('Missing group columns.');
 const rows=sheet.getRange(`A${headerRow}:K${lastRow}`).values;
 const reordered=rows.map(row=>creationHeaders.Path.map(name=>headers.includes(name) ? row[headers.indexOf(name)] : ''));
 sheet.getRange(`F${headerRow}:K${lastRow}`).values=reordered.map(row=>row.slice(5));
 sheet.getRange(`F${headerRow}:K${headerRow}`).values=[creationHeaders.Path.slice(5)];
}
if(opts.has('--reorder-audiences')) {
 const sheet=wb.worksheets.getItem('Path');
 reorderAudienceColumns(sheet,1,101);
 sheet.getRange('H2:H101').dataValidation=null;
 sheet.getRange('F2:F101').dataValidation={rule:{type:'list',values:['User Group','Person']},errorAlert:{style:'stop',title:'Audience Type',message:'Choose User Group or Person.'}};
 sheet.getRange('F1:F101').format.columnWidth=20;
 sheet.getRange('G1:H101').format.columnWidth=28;
 const examples=wb.worksheets.getItem('Examples');
 reorderAudienceColumns(examples,8,15);
 wb.recalculate();
 await fs.mkdir(path.dirname(out),{recursive:true});
 await (await SpreadsheetFile.exportXlsx(wb)).save(out);
 await fs.rm(`${out}.inspect.ndjson`,{force:true});
 if(opts.has('--preview-dir')) {
  const dir=opts.get('--preview-dir');await fs.mkdir(dir,{recursive:true});
  for(const [name,range] of [['Path','E1:K4'],['Examples','E8:K15']]) await fs.writeFile(path.join(dir,`${name}.png`),new Uint8Array(await (await wb.render({sheetName:name,range,scale:1,format:'png'})).arrayBuffer()));
 }
 console.log(JSON.stringify({output:out,status:'audience_columns_reordered'}));process.exit(0);
}
function table(sheet, headers, lastRow=101) {
 const end=String.fromCharCode(64+headers.length);
 sheet.showGridLines=false;
 sheet.getRange(`A1:${end}${lastRow}`).format.font={name:'Arial',size:11,color:'#243746'};
 sheet.getRange(`A1:${end}${lastRow}`).format.columnWidth=28;
 sheet.getRange(`A1:${end}${lastRow}`).format.rowHeight=32;
 sheet.getRange(`A1:${end}${lastRow}`).setNumberFormat('@');
 sheet.getRange(`A2:${end}${lastRow}`).format.fill='#FFF8E7';
 sheet.getRange(`A1:${end}1`).values=[headers];
 sheet.getRange(`A1:${end}1`).format.fill='#334D63';
 sheet.getRange(`A1:${end}1`).format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'};
 sheet.getRange(`A1:${end}1`).format.wrapText=true;
 sheet.getRange(`A1:${end}1`).format.rowHeight=45;
 sheet.freezePanes.freezeRows(1);
}
if(opts.has('--refresh-audiences')) {
 const pathSheet=wb.worksheets.getItem('Path');
 reorderAudienceColumns(pathSheet,1,101);
 pathSheet.getRange('H2:H101').dataValidation=null;
 pathSheet.getRange('F2:F101').dataValidation={rule:{type:'list',values:['User Group','Person']},errorAlert:{style:'stop',title:'Audience Type',message:'Choose User Group or Person.'}};
 pathSheet.getRange('F1:F101').format.columnWidth=20;
 pathSheet.getRange('G1:H101').format.columnWidth=28;
 pathSheet.getRange('I1:I101').format.columnWidth=30;
 pathSheet.getRange('J1:J101').format.columnWidth=24;
 pathSheet.getRange('K1:K101').format.columnWidth=36;
 const notes=wb.worksheets.getItem('Instructions');
 const rows=notes.getUsedRange().values.map(row=>row.slice(0,2));
 for(const row of rows) {
  if(row[0]==='Private User Groups') row[1]='For Private visibility choose Audience Type User Group. Use User Group Name or Number. Separate groups with commas. Pair both columns in the same order.';
  if(['Open/Public groups','Open/Public visibility'].includes(row[0])) row[1]='For Open/Public visibility, all audience fields are ignored and reported. No audience rows are prepared.';
 }
 rows.push(['Person audience','For Private visibility choose Person. Enter one person name, number or email. If multiple person fields are supplied, all must resolve to the same person. Names can contain commas.'],
 ['Audience selection','Only the selected type is linked. Other type columns are ignored and reported. Legacy group-only workbooks remain supported.'],
 ['Person validation','Require one accessible exact match. Ambiguous or invalid references require correction. Existing audiences are preserved. Association alone does not run indexing.']);
 notes.getRange(`A1:B${rows.length}`).values=rows;
 notes.getRange(`A${rows.length-2}:B${rows.length}`).format={font:{name:'Arial',size:11,color:'#243746'},rowHeight:60,wrapText:true};
 const examples=wb.worksheets.getItem('Examples');
 examples.getRange('A7:K40').clear({applyTo:'all'});
 examples.getRange('J7:K40').format.columnWidth=28;
 writeCreationExamples(examples);
 wb.recalculate();
 console.log((await wb.inspect({kind:'table',range:'Path!A1:K2',include:'values',tableMaxRows:2,tableMaxCols:11,maxChars:1400})).ndjson);
 await fs.mkdir(path.dirname(out),{recursive:true});
 await (await SpreadsheetFile.exportXlsx(wb)).save(out);
 await fs.rm(`${out}.inspect.ndjson`,{force:true});
 if(opts.has('--preview-dir')) {
  const dir=opts.get('--preview-dir');await fs.mkdir(dir,{recursive:true});
  for(const [name,range] of [['Path','F1:K4'],['Examples','F7:K16'],['Instructions',`A14:B${rows.length}`]]) {
   await fs.writeFile(path.join(dir,`${name}.png`),new Uint8Array(await (await wb.render({sheetName:name,range,scale:1,format:'png'})).arrayBuffer()));
  }
 }
 console.log(JSON.stringify({output:out,status:'audience_columns_updated'}));
 process.exit(0);
}
if(!opts.has('--input')) {
 for(const [name,columns] of Object.entries(creationHeaders)) table(wb.worksheets.add(name),columns);
 for(const [name,column,values] of [
  ['Path','E',['Draft']], ['Path','F',['User Group','Person']], ['Activities','C',['Course','Self-Paced','Event']],
  ['Sections','E',['All activities required']], ['Activities','G',['Defined at Section Level']]
 ]) wb.worksheets.getItem(name).getRange(`${column}2:${column}101`).dataValidation={rule:{type:'list',values}};
}
const sheet=wb.worksheets.add('Changes');
const headers=['Action','Path Identifier Type','Path Identifier','Section Reference Type','Section Reference','Section Title','Activity Type','Activity Reference Type','Activity Reference'];
sheet.showGridLines=false;
sheet.getRange('A1:I101').format.font={name:'Arial',size:11,color:'#243746'};
sheet.getRange('A1:I101').format.columnWidth=27;
sheet.getRange('A1:I101').format.rowHeight=30;
sheet.getRange('A1:I101').setNumberFormat('@');
sheet.getRange('A2:I101').format.fill='#FFF8E7';
sheet.getRange('A1:I1').values=[headers];
sheet.getRange('A1:I1').format.fill='#334D63';
sheet.getRange('A1:I1').format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'};
sheet.getRange('A1:I1').format.wrapText=true;
sheet.getRange('A1:I1').format.rowHeight=45;
sheet.freezePanes.freezeRows(1);
for(const [col,values] of Object.entries({A:['Add Section','Add Activity','Remove Section'],B:['Learning Item Number','Learning Item ID'],D:['Section Number','Section ID','New Section Key'],G:['Course','Self-Paced','Event'],H:['Title','Learning Item Number']})) {
  sheet.getRange(`${col}2:${col}101`).dataValidation={rule:{type:'list',values},errorAlert:{style:'stop',title:'Choose an option',message:'Select a supported value.'}};
}
// Separate names avoid altering existing creation instructions/examples on import.
const guide=wb.worksheets.add(opts.has('--input')?'Change Instructions':'Instructions');
const notes=[['Topic','Instructions'],
 ['Create a path','Use Path, Sections and Activities for creation. Keep Changes empty. Path Key links all creation rows; Section Key binds In Section; Activity Key binds After. These are local references, not Fusion IDs.'],
 ['Path and sections','Enter a title and desired visibility. Draft is the creation state. Give each section a unique key, title and positive order within its path. Use All activities required where intended.'],
 ['Activities','Enter existing Course, Self-Paced or Event titles. In Section uses a Section Key from the same path. After uses an Activity Key in that section; blank means first. Use Defined at Section Level where intended.'],
 ['Access choices','This blank template has no tenant lookup data. Before offering a ready-to-fill creation workbook, the skill populates verified access meanings and section-dependent In Section/After choices. Do not guess lookup codes.'],
 ['Examples','Examples is reference only, never imported. Replace synthetic titles and retain local key links when copying into inputs. Access meanings in samples require target validation.'],
 ['Existing path','Every row requires the existing path number or ID. Changes never creates or deletes the path itself. Keep identifiers as text.'],
 ['Add a section','Choose Add Section, New Section Key, a local key and Section Title. Use a separate Add Activity row with the same path and New Section Key to include an activity.'],
 ['Add an activity','Choose Add Activity and Course, Self-Paced or Event. Supply an existing catalog title or learning item number. For an existing section, use its section number or ID.'],
 ['Remove a section','Choose Remove Section and its exact existing section number or ID. Leave title and activity fields blank. The skill reads and previews the section and contained activities before deletion.'],
 ['Link new rows','Each New Section Key must have one Add Section row for the same path. References work regardless of row order. Ambiguous names require selection.'],
 ['Sequence and completion','The skill reads current ordering, completion and access rules and asks for missing choices before preparation. Row order is not a sequencing instruction.'],
 ['Preserve creation','Use Path, Sections and Activities for new paths. Submit creation and Changes rows separately; neither reader silently drops mixed input.'],
 ['Approval','The skill resolves technical IDs and URL keys, checks live metadata, and presents a Data Loader preview. Filling this workbook does not authorize submission.'],
 ['Private User Groups','On Path, choose Audience Type User Group and supply User Group Name or User Group Number. Separate multiple entries with commas. When both are supplied, pair in the same order and verify they identify the same active processed group.'],
 ['Open/Public groups','Ignore User Group Name/Number when visibility is Open/Public and report skipped entries. Never prepare audience rows from ignored cells.'],
 ['Optional audiences','Audience setup is optional, including for Private paths. Leave audience fields blank when no association is requested. Direct requests support the same Person and User Group choices without a workbook.'],
 ['Group validation','Resolve exact names/numbers before linking. Missing, ambiguous, inactive, unprocessed or mismatched groups need correction. Ask the user; continue valid path creation with audience links pending. Never link an invalid group or create a group implicitly.'],
 ['Person audience','Choose Audience Type Person for Private visibility. Enter one person name, number or email. Multiple person fields must resolve to the same person. Other type columns are ignored and reported.'],
 ['Not offered','Whole-path deletion, activity removal and in-place activity/section edits are not offered in this template.']];
guide.getRange(`A1:B${notes.length}`).values=notes;
guide.getRange(`A1:B${notes.length}`).format.font={name:'Arial',size:11,color:'#243746'};
guide.getRange(`A1:A${notes.length}`).format.columnWidth=28;
guide.getRange(`B1:B${notes.length}`).format.columnWidth=100;
guide.getRange(`A1:B${notes.length}`).format.wrapText=true;
guide.getRange(`A1:B${notes.length}`).format.rowHeight=60;
guide.getRange('A1:B1').format.fill='#334D63';
guide.getRange('A1:B1').format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'};
guide.showGridLines=false;
const examples=wb.worksheets.add(opts.has('--input')?'Change Examples':'Examples');
examples.getRange('A1:I4').values=[headers,
 ['Add Section','Learning Item Number','OLC_EXAMPLE','New Section Key','new-section','Example Section','','',''],
 ['Add Activity','Learning Item Number','OLC_EXAMPLE','New Section Key','new-section','','Self-Paced','Title','Example Catalog Item'],
 ['Remove Section','Learning Item Number','OLC_EXAMPLE','Section Number','SECTION_EXAMPLE','','','','']];
examples.getRange('A1:I4').setNumberFormat('@');
examples.getRange('A1:I4').format.columnWidth=27;
examples.getRange('A1:I4').format.rowHeight=45;
examples.getRange('A1:I4').format.wrapText=true;
examples.getRange('A1:I4').format.font={name:'Arial',size:11,color:'#243746'};
examples.getRange('A1:I1').format.fill='#334D63';
examples.getRange('A1:I1').format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'};
examples.showGridLines=false;
function writeCreationExamples(examples) {
 const tables=[
  [7,'Path examples — reference only, not imported',creationHeaders.Path,[
    ['sample-onboarding','Sample Onboarding — names','','Private','Draft','User Group','Sample Managers, Sample HR Partners','','','',''],
    ['sample-manager','Sample Manager Development — numbers','','Private','Draft','User Group','','UG_SAMPLE_001, UG_SAMPLE_002','','',''],
    ['sample-paired','Paired group selections','','Private','Draft','User Group','Sample Managers, Sample HR Partners','UG_SAMPLE_001, UG_SAMPLE_002','','',''],
    ['sample-open','Open path — audience ignored','','Public','Draft','User Group','Ignored Group','UG_IGNORED','','',''],
    ['sample-person-name','Person by name','','Private','Draft','Person','','','Sample Learner','',''],
    ['sample-person-number','Person by number','','Private','Draft','Person','','','','P_SAMPLE_001',''],
    ['sample-person-email','Person by email','','Private','Draft','Person','','','','','learner@example.invalid']]],
  [18,'Sections — access meanings require target validation',creationHeaders.Sections,[
    ['sample-onboarding','getting-started','Getting Started','1','All activities required','Anytime'],
    ['sample-manager','foundations','Foundations','1','All activities required','Anytime'],
    ['sample-manager','practice','Practice','2','All activities required','After completing previous section']]],
  [25,'Activities — display order is separate from access order',creationHeaders.Activities,[
    ['sample-onboarding','welcome','Self-Paced','Sample Welcome','getting-started','','Defined at Section Level','Anytime'],
    ['sample-onboarding','essentials','Self-Paced','Sample Essentials','getting-started','welcome','Defined at Section Level','Anytime'],
    ['sample-manager','foundation-1','Course','Sample Foundation One','foundations','','Defined at Section Level','Anytime'],
    ['sample-manager','foundation-2','Course','Sample Foundation Two','foundations','foundation-1','Defined at Section Level','Anytime'],
    ['sample-manager','practice-1','Self-Paced','Sample Practice One','practice','','Defined at Section Level','Anytime'],
    ['sample-manager','practice-2','Self-Paced','Sample Practice Two','practice','practice-1','Defined at Section Level','Anytime']]]
 ];
 for(const [row,title,columns,rows] of tables) {
  examples.getRange(`A${row}`).values=[[title]];
  const area=examples.getRangeByIndexes(row,0,rows.length+1,columns.length);
  area.setNumberFormat('@'); area.values=[columns,...rows];
  area.format.font={name:'Arial',size:11,color:'#243746'};
  area.format.rowHeight=48; area.format.wrapText=true;
  examples.getRangeByIndexes(row,0,1,columns.length).format={fill:'#334D63',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'}};
 }
}
if(!opts.has('--input')) writeCreationExamples(examples);

wb.recalculate();
await fs.mkdir(path.dirname(out),{recursive:true});
console.log((await wb.inspect({kind:'table',range:'Changes!A1:I3',include:'values,formulas',tableMaxRows:3,tableMaxCols:9,maxChars:1200})).ndjson);
await (await SpreadsheetFile.exportXlsx(wb)).save(out);
await fs.rm(`${out}.inspect.ndjson`,{force:true});
if(opts.has('--preview-dir')) {
  const dir=opts.get('--preview-dir'); await fs.mkdir(dir,{recursive:true});
  for(const [name,range] of [['Changes','A1:I5'],[guide.name,'A1:B15'],[examples.name,opts.has('--input')?'A1:I4':'A1:K32'],...(!opts.has('--input')?Object.entries(creationHeaders).map(([name,cols])=>[name,`A1:${String.fromCharCode(64+cols.length)}5`]):[])]) {
    const image=await wb.render({sheetName:name,range,scale:1,format:'png'});
    await fs.writeFile(path.join(dir,`${name}.png`),new Uint8Array(await image.arrayBuffer()));
  }
}
console.log(JSON.stringify({output:out,status:'template_created',direct_load_supported:false}));
