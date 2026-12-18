/** Macro-free business intake. Core and the create/update owners retain execution. */
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {randomUUID} from 'node:crypto';

export const labels = ['Row reference (intake only)','Number','Format','Title','Summary','Description','Source kind','Web URL','Questionnaire name','Questionnaire number','Content file reference (intake only)','Expected effort (seconds)','Languages','Publisher','Business driver','Learning level',
  'Learning objective','Ideal learner','Catalog visibility start date','Catalog visibility end date',
  'Author','Instructor','Catalog administration profile','Notification pattern',
  'Expected effort hours','Expected effort minutes','Course number','Course title',
  'Visibility in the Learning Catalog','Learning Items That Can Override the Selected Visibility',
  'Audience selection criteria','Audience reference kind','Audience','Evaluation questionnaire name','Evaluation questionnaire code','Evaluation questionnaire version','Evaluation required','Evaluation available when'];
export const maxRows = 1000;
const last = 'AL';
const endRow = maxRows + 1;
export const sourceKinds = ['URL','AICC URL','Questionnaire','File'];
// A recorded live lookup snapshot, not an exhaustive restriction on future input.
const snapshotPath=path.resolve(path.dirname(await fs.realpath(fileURLToPath(import.meta.url))),
  '../manage-self-paced-learning/references/spl-template-choices.json');
export const defaultSnapshot=JSON.parse(await fs.readFile(snapshotPath,'utf8'));
export const defaultChoices=defaultSnapshot.choices;
const choiceColumns = {Format:'A',Languages:'B',Publisher:'C','Business driver':'D',
  'Learning level':'E','Notification pattern':'F'};
const stableChoices = {G:sourceKinds,H:['Open','Private'],
  I:['Specialization','Community','Specialization; Community','None'],
  J:['User Group','Person'],K:['name','number'],L:['number','email','name'],
  M:['name','number','email'],N:['']};
const inputColumns = {Format:'C',Languages:'M',Publisher:'N','Business driver':'O',
  'Learning level':'P','Notification pattern':'X'};

export function templatePlan(overrides = {}) {
  if (!overrides || typeof overrides !== 'object' || Array.isArray(overrides)
      || Object.keys(overrides).some(k => !Object.hasOwn(defaultChoices,k))) {
    throw new Error('Choices must be an object using only Format, Languages, Publisher, Business driver, Learning level or Notification pattern.');
  }
  const choices = Object.fromEntries(Object.entries(defaultChoices).map(([k,v]) => [k,[...v]]));
  for (const [field,values] of Object.entries({...defaultChoices,...overrides})) {
    if (!Array.isArray(values) || values.length > maxRows
        || values.some(v => typeof v !== 'string' || !v.trim() || v !== v.trim()
          || v.length > 255 || /[\x00-\x1f]/.test(v) || v.startsWith('='))
        || new Set(values.map(v => v.toLowerCase())).size !== values.length) {
      throw new Error('Each choices list must contain at most 1,000 unique nonblank literal names/codes of at most 255 characters.');
    }
    choices[field] = [...values];
  }
  return {version:2,labels:[...labels],maxRows,sourceKinds:[...sourceKinds],choices,
    required:['Title','one link or file'],
    languageInput:'Language names; multiple names separated by semicolons. Existing codes also accepted.',
    formatInput:'PDF: Document; AICC URL: Online Course. Other web links: choose a current Fusion format during review.',
    choiceBasis:'Recorded enabled Fusion lookup options; additional manual names/codes remain editable and are checked during review.',
    choiceSources:Object.fromEntries(Object.keys(choices).map(field=>[field,Object.hasOwn(overrides,field)
      ? {kind:'supplied_choices',source:'Supplied choices',environment:'',observed_at:''}
      : {...defaultSnapshot.source,source:defaultSnapshot.fields[field].lookup_type}])),
    operations:{create:'Title and one source; optional custom Number.',update:'Exact Number and supported changed metadata only; leave create-only fields blank.'},
    customValuesAllowed:true,multipleValues:'Languages and Audience accept semicolon-separated literal values.',
    defaults:'Blank optional cells omit values. Blank Number requests generation only in create mode.',
    formulaCells:false};
}

const notes = [
  ['Start here','Enter one item per row on Items (up to 1,000). Tell the reviewer whether this workbook is for Create or Update. Return it for review; this file cannot submit a load.'],
  ['Create','Provide a Title and one link or file reference. Leave blank for a Fusion-generated number, or supply your own unique Number. Known formats are suggested; current choices are checked during review.'],
  ['Update','Provide the exact existing Number and only the metadata to change. Blank cells preserve current values; they do not clear them. A Number alone does not select Update. Use a separate workbook for creates and updates.'],
  ['Update scope','Leave Format, source, Course, catalog visibility, override and audience columns blank for a metadata update. These changes need their own workflow. Existing content is preserved; unsupported populated fields remain review errors.'],
  ['Dropdowns','Use the cell arrow for suggestions. You can still enter another name/code, Public as an Open alias, or a semicolon-separated list. A dropdown is not proof that a value is enabled in your Fusion environment.'],
  ['Choices sheet','Lists use the recorded Fusion lookup snapshot. Source, date and target are recorded on Choices. Type another exact name/code for future values or another target; current validity is checked during review. Keep the Items column names unchanged.'],
  ['Format','PDF suggests Document; AICC URL suggests Online Course. Other links can use another current format. Explicit choices are preserved and verified.'],
  ['Summary / Description','Summary is the short description. Description is the full long description. Exact approved text is preserved.'],
  ['Source kind','Choose URL, AICC URL, Questionnaire or File. Mark AICC links explicitly. For Questionnaire, choose Assessment or Observation Checklist format and supply an existing active questionnaire name or code and version when needed.'],
  ['Web URL','Provide a valid HTTP(S) learner URL, including https:// or http://. Checks cover syntax only; access to licensed or authenticated destinations is not required.'],
  ['Files','PDF, MP4, PPTX/PPSX and SCORM files need target and final-status qualification. File and row references identify attachments/input rows only; they are not learning metadata.'],
  ['Languages','Pick one suggestion or type multiple names/codes separated by semicolons, such as English; French. Standard Excel dropdowns select one value at a time; multiple values remain literal text.'],
  ['Effort','Use seconds OR hours plus minutes (minutes must be below 60). Both representations may be supplied only when their totals agree. Zero is allowed; blank omits effort. Fractional units must total whole seconds.'],
  ['Visibility dates','Enter an Excel calendar date or YYYY-MM-DD. Do not add a time. End date must not precede start date.'],
  ['Author / Instructor','Supply an exact person number, email or name. Ambiguous names need clarification. These fields remain free text; the template does not contain a person directory.'],
  ['Catalog profile','An explicit row choice overrides the reviewed default for creation, or requests a separate destination-profile check for an update. Profile identity and your access are verified in the target.'],
  ['Lookup-backed fields','Publisher, business driver, level and notification pattern use current Fusion names/codes. Suggestions are editable; other enabled target choices are retained for review.'],
  ['Objective / Ideal learner','Enter the exact learning objective and intended learner. These are separate from the full Description and from access audiences.'],
  ['Course association','For creation, supply the existing Course number, exact title, or both. The Course owner prepares the association after SPL verification and indexing. Its exact load needs separate approval.'],
  ['Evaluation','For new Self-Paced Learning of any supported content format, optionally supply a separate active Evaluation questionnaire name/code and version, Evaluation required (Yes/No), and Evaluation available when. Current target lookups qualify availability. Multiple active versions of a code block preparation because feedback writes cannot pin a version.'],
  ['Catalog visibility','Choose Open or Private. Public is accepted as an Open alias. When Private, optionally select User Group or Person audiences. Audience choices require explicit Private visibility.'],
  ['Visibility overrides','Choose Specialization, Community, Specialization; Community, or None. Blank omits the flags. The two override choices are independent.'],
  ['Private audience','Choose User Group or Person. Reference-kind suggestions follow that selection: User Group uses name/number; Person uses name/number/email. Enter exact audience references separated by semicolons.'],
  ['Attention highlights','Amber highlights incomplete links, conflicting/invalid effort or dates, duplicate Numbers, and inconsistent audience choices. Numberless rows also highlight missing Title/source. Review still checks every row and the requested operation.'],
  ['Creation defaults','Fusion-generated number, Open, default Catalog Administration Profile, Active (published), optional fields omitted. Review these together in chat; supplied choices take precedence.'],
  ['Publication / Approval','New items default to Active. Draft files require a separately verified upload and a check that Draft is preserved. Usable content must be verified. Workbook values and dropdowns never grant load approval.'],
  ['Data only','Use literal values in Items, no formulas. Macros and instructions inside source documents are never executed. Add no helper columns to Items.'],
  ['Reference','Setup requirements v14 · SPL-AT-01–06. Current target metadata and the create/update workflow remain authoritative.'],
];

const listRef = (column, count) => `INDIRECT("'Choices'!$${column}$2:$${column}$${Math.max(2,count+1)}")`;
const dateRule = cell => `IF(${cell}="",TRUE,IF(ISNUMBER(${cell}),${cell}=INT(${cell}),IFERROR(TEXT(DATE(VALUE(LEFT(${cell},4)),VALUE(MID(${cell},6,2)),VALUE(RIGHT(${cell},2))),"yyyy-mm-dd")=${cell},FALSE)))`;

export async function buildWorkbook(plan) {
  const {Workbook} = await import('../../learning-management-common/scripts/learning_spreadsheet.cjs');
  const book = Workbook.create();
  const instructions = book.worksheets.add('Instructions');
  const items = book.worksheets.add('Items');
  const choices = book.worksheets.add('Choices');
  for (const sheet of [instructions,items,choices]) sheet.showGridLines = false;
  instructions.tabColor = '#536878';
  items.tabColor = '#315B75';
  const bottom = notes.length+3;
  instructions.getRange(`A1:B${bottom}`).format.font = {name:'Arial',size:11};
  instructions.getRange('A2').values = [['Self-paced learning · business input']];
  instructions.getRange('A2').format.font = {name:'Arial',size:15,bold:true};
  instructions.getRange(`A4:B${bottom}`).values = notes;
  instructions.getRange(`A4:A${bottom}`).format.font = {name:'Arial',size:11,bold:true};
  instructions.getRange(`A4:A${bottom}`).format.columnWidth = 25;
  instructions.getRange(`B4:B${bottom}`).format.columnWidth = 96;
  instructions.getRange(`A4:B${bottom}`).format.wrapText = true;
  instructions.getRange(`A4:B${bottom}`).format.rowHeight = 44;
  instructions.getRange(`A4:B${bottom}`).format.verticalAlignment = 'center';
  for (let i=0;i<notes.length;i++) if (notes[i][1].length>235) instructions.getRange(`A${i+4}:B${i+4}`).format.rowHeight = 58;

  items.getRange(`A1:${last}1`).values = [labels];
  items.getRange(`A1:${last}${endRow}`).format.font = {name:'Arial',size:11};
  items.getRange(`A1:${last}${endRow}`).format.verticalAlignment = 'center';
  items.getRange(`A1:${last}${endRow}`).format.columnWidth = 24;
  items.getRange(`A1:${last}1`).format.fill = '#DCE8ED';
  items.getRange(`A1:${last}1`).format.font = {name:'Arial',size:11,bold:true,color:'#17365D'};
  items.getRange(`A1:${last}1`).format.wrapText = true;
  items.getRange(`A1:${last}1`).format.rowHeight = 82;
  items.getRange(`A2:${last}${endRow}`).format.rowHeight = 24;
  items.getRange(`A2:${last}${endRow}`).setNumberFormat('@');
  items.getRange(`D1:F${endRow}`).format.columnWidth = 38;
  items.getRange(`H1:H${endRow}`).format.columnWidth = 40;
  items.getRange(`AC1:AG${endRow}`).format.columnWidth = 36;
  items.getRange(`L2:L${endRow}`).setNumberFormat('General');
  items.getRange(`Y2:Z${endRow}`).setNumberFormat('General');
  items.getRange(`S2:T${endRow}`).setNumberFormat('yyyy-mm-dd');

  const choiceHeaders = ['Format options','Language options','Publisher options','Business driver options',
    'Level options','Notification options','Source kinds','Catalog visibility','Visibility overrides',
    'Audience criteria','User Group references','Person references','All reference kinds','No selection'];
  choices.getRange('A1:N1').values = [choiceHeaders];
  choices.getRange('A1:N1').format.fill = '#DCE8ED';
  choices.getRange('A1:N1').format.font = {name:'Arial',size:11,bold:true};
  choices.getRange('A1:N1').format.wrapText = true;
  choices.getRange('A1:N1').format.rowHeight = 44;
  choices.getRange('A1:N1').format.columnWidth = 27;
  let longest=4;
  for (const [field,column] of Object.entries(choiceColumns)) {
    const values=plan.choices[field];longest=Math.max(longest,values.length);
    if(values.length)choices.getRange(`${column}2:${column}${values.length+1}`).values=values.map(v=>[v]);
  }
  for (const [column,values] of Object.entries(stableChoices)) choices.getRange(`${column}2:${column}${values.length+1}`).values=values.map(v=>[v]);
  choices.getRange(`A2:N${longest+1}`).format.font={name:'Arial',size:11};
  choices.getRange(`A2:N${longest+1}`).setNumberFormat('@');
  choices.getRange(`A2:N${longest+1}`).format.rowHeight=24;
  choices.getRange(`A${longest+3}:F${longest+4}`).format.font={name:'Arial',size:11};
  choices.getRange(`A${longest+3}`).values=[['Type another exact name/code on Items for future values. The recorded lists do not block manual entries; current Fusion validity is checked during review.']];
  choices.getRange(`A${longest+4}`).values=[['Lists do not refresh automatically. Regenerate to extend a list. Control choices in columns G:N are defined by the supported workflow.']];
  const provenanceTop=longest+6;
  const provenance=Object.entries(plan.choiceSources).map(([field,source])=>[field,source.source,
    source.observed_at?source.observed_at.slice(0,19).replace('T',' ')+' UTC':'Not recorded',
    plan.choices[field].length,source.environment||'Verify target']);
  choices.getRange(`A${provenanceTop}:E${provenanceTop}`).values=[['Field','Lookup source','Observed (UTC)','Option count','Target']];
  choices.getRange(`A${provenanceTop}:E${provenanceTop}`).format.fill='#DCE8ED';
  choices.getRange(`A${provenanceTop}:E${provenanceTop}`).format.font={name:'Arial',size:11,bold:true};
  choices.getRange(`A${provenanceTop+1}:E${provenanceTop+6}`).values=provenance;
  choices.getRange(`A${provenanceTop+1}:E${provenanceTop+6}`).format.font={name:'Arial',size:11};
  choices.getRange(`A${provenanceTop}:E${provenanceTop+6}`).format.wrapText=true;
  choices.getRange(`A${provenanceTop}:E${provenanceTop+6}`).format.rowHeight=44;
  choices.getRange(`A${provenanceTop}:E${provenanceTop+6}`).format.verticalAlignment='center';
  choices.getRange(`D${provenanceTop+1}:D${provenanceTop+6}`).setNumberFormat('0');
  choices.getRange(`D${provenanceTop}:D${provenanceTop+6}`).format.horizontalAlignment='center';
  choices.freezePanes.freezeRows(1);

  function validation(column,rule,message) {
    items.getRange(`${column}2:${column}${endRow}`).dataValidation={rule,
      errorAlert:{style:'warning',title:'Review this value',message}};
  }
  for (const [field,column] of Object.entries(inputColumns)) {
    if (plan.choices[field].length) validation(column,{type:'list',formula1:listRef(choiceColumns[field],plan.choices[field].length)},
      field==='Languages'?'Choose one suggestion, or continue with literal names/codes separated by semicolons.':'Suggestions are not exhaustive. Continue to retain another exact target name/code for review.');
  }
  for (const [column,choice] of [['G','G'],['AC','H'],['AD','I']]) validation(column,{type:'list',formula1:listRef(choice,stableChoices[choice].length)},
    column==='AC'?'Choose Open or Private; Public remains accepted as an Open alias.':'Choose a suggestion or retain another supplied literal value for review.');
  validation('AE',{type:'list',formula1:`IF(UPPER(TRIM($AC2))="PRIVATE",${listRef('J',2)},${listRef('N',1)})`},'Audience selection applies to Private visibility. Use User Group or Person.');
  validation('AF',{type:'list',formula1:`IF(TRIM($AC2)<>"Private",${listRef('N',1)},IF(TRIM($AE2)="User Group",${listRef('K',2)},${listRef('L',3)}))`},'Use name/number for User Group, or name/number/email for Person.');
  validation('L',{type:'whole',operator:'greaterThanOrEqual',formula1:0},'Use nonnegative whole seconds. If hours/minutes are also supplied, the totals must agree.');
  validation('Y',{type:'decimal',operator:'greaterThanOrEqual',formula1:0},'Use nonnegative hours. Fractional units must resolve to whole seconds.');
  validation('Z',{type:'custom',formula1:'OR(Z2="",AND(ISNUMBER(Z2),Z2>=0,Z2<60))'},'Use minutes from zero up to, but not including, 60.');
  validation('S',{type:'custom',formula1:dateRule('S2')},'Use an Excel calendar date or YYYY-MM-DD, without a time.');
  validation('T',{type:'custom',formula1:dateRule('T2')},'Use an Excel calendar date or YYYY-MM-DD, without a time.');

  const attention={fill:'#FFF2CC',font:{color:'#9C5700',bold:true}};
  const mark=(range,formula)=>items.getRange(range).conditionalFormats.addCustom(formula,attention);
  mark(`D2:D${endRow}`,'AND(COUNTA($A2:$AL2)>0,$B2="",$D2="")');
  mark(`H2:H${endRow}`,'AND(COUNTA($A2:$AL2)>0,$B2="",$H2="",$I2="",$J2="",$K2="")');
  mark(`H2:H${endRow}`,'AND($H2<>"",LEFT(LOWER($H2),7)<>"http://",LEFT(LOWER($H2),8)<>"https://")');
  mark(`B2:B${endRow}`,`AND($B2<>"",COUNTIFS($B$2:$B$${endRow},$B2)>1)`);
  mark(`G2:G${endRow}`,'UPPER(TRIM($G2))="QUESTIONNAIRE"');
  const mismatch='IF(AND(ISNUMBER($L2),OR($Y2="",ISNUMBER($Y2)),OR($Z2="",ISNUMBER($Z2)),COUNT($Y2:$Z2)>0),ABS($L2-($Y2*3600+$Z2*60))>0.0000001,FALSE)';
  for(const range of [`L2:L${endRow}`,`Y2:Z${endRow}`])mark(range,mismatch);
  mark(`L2:L${endRow}`,'IF($L2="",FALSE,IF(ISNUMBER($L2),OR($L2<0,$L2<>INT($L2)),TRUE))');
  mark(`Y2:Y${endRow}`,'IF($Y2="",FALSE,IF(ISNUMBER($Y2),$Y2<0,TRUE))');
  mark(`Z2:Z${endRow}`,'IF($Z2="",FALSE,IF(ISNUMBER($Z2),OR($Z2<0,$Z2>=60),TRUE))');
  mark(`Y2:Z${endRow}`,'IF(AND(OR($Y2="",ISNUMBER($Y2)),OR($Z2="",ISNUMBER($Z2)),COUNT($Y2:$Z2)>0),ABS(($Y2*3600+$Z2*60)-ROUND($Y2*3600+$Z2*60,0))>0.0000001,FALSE)');
  mark(`S2:T${endRow}`,`NOT(${dateRule('S2')})`);
  const asDate=cell=>`IF(ISNUMBER(${cell}),${cell},DATE(VALUE(LEFT(${cell},4)),VALUE(MID(${cell},6,2)),VALUE(RIGHT(${cell},2))))`;
  mark(`S2:T${endRow}`,`IF(OR($S2="",$T2=""),FALSE,IFERROR(${asDate('$T2')}<${asDate('$S2')},TRUE))`);
  mark(`AE2:AG${endRow}`,'AND(COUNTA($AE2:$AG2)>0,UPPER(TRIM($AC2))<>"PRIVATE")');
  mark(`AF2:AF${endRow}`,'AND(UPPER(TRIM($AE2))="USER GROUP",LOWER(TRIM($AF2))="email")');
  mark(`AG2:AG${endRow}`,'AND($AG2<>"",$AE2="")');
  items.freezePanes.freezeRows(1);
  items.freezePanes.freezeColumns(4);
  const table=items.tables.add(`A1:${last}${endRow}`,true,'SelfPacedLearningInput');
  table.style='TableStyleLight9';
  table.showFilterButton=true;
  await book.recalculate();
  return book;
}

function parseArgs(args) {
  const result={positionals:[]};
  for(let i=0;i<args.length;i++) {
    if(['--choices-json','--preview-dir'].includes(args[i])) {
      if(!args[i+1] || args[i+1].startsWith('--'))throw new Error('A path is required after '+args[i]);
      result[args[i]==='--choices-json'?'choicesPath':'previewDir']=args[++i];
    } else if(args[i]==='--dry-run')result.dryRun=true;
    else if(args[i].startsWith('--'))throw new Error('Unknown option: '+args[i]);
    else result.positionals.push(args[i]);
  }
  if(result.positionals.length>2)throw new Error('Use OUTPUT.xlsx and an optional Instructions preview path.');
  return result;
}

export async function main(args=process.argv.slice(2)) {
  if(args.includes('--help')) {
    console.log('Usage: node self_paced_business_template.mjs OUTPUT.xlsx [PREVIEW.png] [--choices-json CHOICES.json] [--preview-dir DIR]\n       node self_paced_business_template.mjs --dry-run [--choices-json CHOICES.json]\nChoices: optional arrays of exact suggestions under Format, Languages, Publisher, Business driver, Learning level and Notification pattern. Empty arrays remove suggestions. No Fusion reads or submissions. Requires ../../learning-management-common/scripts/learning_spreadsheet.cjs for output. Never overwrites an existing output.');
    return;
  }
  const options=parseArgs(args);
  let overrides={};
  if(options.choicesPath) {
    if((await fs.stat(options.choicesPath)).size>1_000_000)throw new Error('Choices file must be at most 1 MB.');
    overrides=JSON.parse(await fs.readFile(options.choicesPath,'utf8'));
  }
  const plan=templatePlan(overrides);
  if(options.dryRun){console.log(JSON.stringify(plan));return;}
  const [destination,legacyPreview]=options.positionals;
  if(!destination?.endsWith('.xlsx'))throw new Error('An explicit .xlsx destination is required.');
  try{await fs.lstat(destination);throw new Error('Preserve the existing workbook; choose a new output path.');}
  catch(error){if(error.code!=='ENOENT')throw error;}
  const book=await buildWorkbook(plan);
  book.recalculate();
  console.log((await book.inspect({kind:'table',range:'Items!AH1:AL2',include:'values,formulas',tableMaxRows:2,tableMaxCols:5,maxChars:1500})).ndjson);
  console.log((await book.inspect({kind:'sheet',include:'id,name',maxChars:1500})).ndjson);
  console.log((await book.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#SPILL!',options:{useRegex:true,maxResults:20},maxChars:1000})).ndjson);
  const {SpreadsheetFile}=await import('../../learning-management-common/scripts/learning_spreadsheet.cjs');
  await fs.mkdir(path.dirname(destination),{recursive:true});
  const temporary=path.join(path.dirname(destination),'.'+path.basename(destination)+'.'+randomUUID()+'.xlsx');
  try{await(await SpreadsheetFile.exportXlsx(book)).save(temporary);await fs.link(temporary,destination);}
  finally{await fs.unlink(temporary).catch(error=>{if(error.code!=='ENOENT')throw error;});}
  async function preview(sheetName,range,file) {
    const blob=await book.render({sheetName,range,scale:1,format:'png'});
    await fs.writeFile(file,new Uint8Array(await blob.arrayBuffer()));
  }
  if(legacyPreview)await preview('Instructions',`A1:B${notes.length+3}`,legacyPreview);
  if(options.previewDir) {
    await fs.mkdir(options.previewDir,{recursive:true});
    const choiceBottom=Math.max(4,...Object.values(plan.choices).map(values=>values.length))+12;
    const views=[['Instructions','A1:B17','instructions-1'],['Instructions',`A18:B${notes.length+3}`,'instructions-2'],
      ['Items','A1:H6','items-core'],['Items','L1:P6','items-metadata'],['Items','S1:Z6','items-dates-effort'],
      ['Items','AA1:AG6','items-audience'],['Items','AH1:AL6','items-evaluation'],['Choices','A1:F20','choices-options-1'],
      ['Choices','G1:N8','choices-controls']];
    if(choiceBottom>20)views.push(['Choices',`A${Math.max(21,choiceBottom-28)}:F${choiceBottom}`,'choices-options-2']);
    for(const [sheet,range,name]of views)await preview(sheet,range,path.join(options.previewDir,name+'.png'));
  }
}

if(process.argv[1] && import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch(error=>{console.error(JSON.stringify({status:'failed',failure_class:error.code==='EACCES'?'artifact_persistence':'input_validation',message:error.message}));process.exitCode=1;});
}
