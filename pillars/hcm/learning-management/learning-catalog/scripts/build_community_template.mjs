// Maintainer-only builder; the published workbook needs no JavaScript runtime.
import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook, SpreadsheetFile} from '../../learning-management-common/scripts/learning_spreadsheet.cjs';
const args = process.argv.slice(2);
if (args.includes('--help')) {
  console.log('build_community_template.mjs --output <new.xlsx> --preview-dir <directory> [--visibility-options <captured-options.json>] [--dry-run]');
  process.exit(0);
}
const argument = name => args[args.indexOf(name) + 1];
if (!args.includes('--output') || !args.includes('--preview-dir')) throw Error('Supply --output and --preview-dir.');
const output = path.resolve(argument('--output'));
const previewDir = path.resolve(argument('--preview-dir'));
const options = args.includes('--visibility-options') ? JSON.parse(await fs.readFile(argument('--visibility-options'),'utf8')) : null;
const visibility = options ? options.values : ['Open','Closed','Secret'];
if (!Array.isArray(visibility) || !visibility.length || new Set(visibility).size !== visibility.length || visibility.some(v=>!['Open','Closed','Secret'].includes(v))) throw Error('Invalid supported visibility options.');
try { await fs.access(output); throw Error('Output already exists.'); } catch (e) { if (e.code !== 'ENOENT') throw e; }
const workbook = Workbook.create();
const instructions = workbook.worksheets.add('Start Here');
instructions.showGridLines = false;
instructions.tabColor = '#788391';
const guide = [
  ['FSCR Communities v4', 'Optional request form'],
  ['1. Fill', 'Use Communities to create or update, Content Links for learning, Members for people, and Member Groups for existing groups.'],
  ['2. Review', 'Return the workbook for validation and a preview. Nothing is uploaded automatically.'],
  ['3. Approve', 'Compatible rows are grouped into loads. Review and approve each load before submission.'],
  ['Editable cells', 'Pale yellow cells are inputs. Dropdowns offer choices. Keep names and numbers as text.'],
  ['Community Ref', 'Choose a local label such as COMM-01. Use it in Content Links, Members or Member Groups to connect the request rows.'],
  ['Create', 'Name is required. Blank visibility defaults to Open; blank contributions defaults to No.'],
  ['Update', 'Choose Name or Number and enter the exact existing Community. Blank fields mean no change.'],
  ['Description', 'Optional description may stay blank. If required on create, the name is proposed as the description for your approval. Blank update means no change.'],
  ['Contributions', 'Yes or No for Official and Topic. Leave blank for Category.'],
  ['Content Links', 'Official/Topic: Course, Self-paced Learning or Learning Path. Topic also accepts Official or Self-service Community. Category: Topic or Official Community. Choose Learning Item to discover a learning type.'],
  ['Parent selection', 'Use Parent Community Ref OR fill the three existing-parent fields; never both.'],
  ['Combined creation', 'Add content to a new Community by referencing its row. Targets must already exist.'],
  ['Updates with links', 'The Community update must be verified before its content changes are prepared.'],
  ['Examples', 'The Examples sheet is guidance only. Copy a relevant example into an input sheet and replace values.'],
  ['Limits', 'Up to 100 populated rows per input sheet. Split larger workbooks. Keep all six sheet names and headers. Lists count towards the 100-link limit.'],
  ['Not included', 'Source group creation, continuous group-manager synchronization, group-rule removal, hierarchy/analysis selection, Community deletion, lifecycle, clearing dates and new target learning items.'],
  ['Feature dates', 'Use YYYY-MM-DD text. Blank dates preserve values. Start must not follow end. Clearing is unsupported.'],
  ['Feature action', 'Use Feature for an existing association. Add with a new parent reference may include dates. Remove dates stay blank.'],
  ['Creation dates', 'Create and verify the parent before adding Self-paced Learning or Community children. Dates also require separate child featuring. Other date-free requests can use combined create. Each load needs approval.'],
  ['Content lists', 'For Number, separate existing numbers with commas. For Name, use one exact name per row; commas stay part of the name.'],
  ['Members', 'One person per row. Choose Full Name, Person Number, Email, Username or Person ID; select Required, Voluntary or Manager.'],
  ['Membership processing', 'Compatible additions are grouped up to 20 per load. Conditional Process User Access is included in the preview when applicable.'],
  ['Member Groups', 'Select an existing processed User Group by Name or Number. Choose Required or Voluntary for a group membership rule. Manager with Once adds current participants as individual managers; future group changes are not synchronized.'],
  ['Group evaluation', 'Required/Voluntary: blank evaluation defaults to Continuous; blank withdrawal defaults to Yes. Explicit Once/Continuous and Yes/No are preserved. Managers use Once with blank withdrawal.'],
  ['Group readiness', 'Group operations are checked against the environment before a preview. Continuous may require configuration changes. No setting is silently dropped.'],
  ['Privacy', 'Keep completed workbooks in approved private storage. Do not include passwords, tokens or environment URLs.'],
  ['Validation', 'No formulas, macros, hidden input rows/columns or merged input cells. Errors block the whole workbook.'],
  ['Environment', 'The selected FSCR project and active Run Book determine the environment outside this workbook.'],
];
if (options) guide.push(['Visibility choices', `Active supported choices captured ${options.read_at}: ${visibility.join(', ')}. Choices are rechecked before preview.`]);
instructions.getRange(`A1:B${guide.length}`).values = guide;
instructions.getRange(`A1:B${guide.length}`).format.font = {name:'Arial',size:11,color:'#243746'};
instructions.getRange(`A1:B${guide.length}`).format.rowHeight = 43;
instructions.getRange(`A1:B${guide.length}`).format.wrapText = true;
instructions.getRange('A1:A20').format.columnWidth = 27;
instructions.getRange('B1:B20').format.columnWidth = 110;
instructions.getRange(`A${guide.findIndex(row=>row[0]==='Member Groups')+1}:B${guide.findIndex(row=>row[0]==='Member Groups')+1}`).format.rowHeight = 66;
instructions.getRange(`A${guide.findIndex(row=>row[0]==='Creation dates')+1}:B${guide.findIndex(row=>row[0]==='Creation dates')+1}`).format.rowHeight = 66;
instructions.getRange('A1:B1').format.font = {name:'Arial',size:15,bold:true,color:'#243746'};
const headers = {
  Communities: ['Community Ref','Action','Community Type','Find Existing By','Existing Community','Name / New Name','Description','Visibility','Allow Member Contributions','Feature Start Date','Feature End Date'],
  'Content Links': ['Link Ref','Action','Parent Community Ref','Parent Community Type','Find Parent By','Existing Parent','Content Type','Find Content By','Existing Content','Feature Start Date','Feature End Date'],
  Members: ['Member Ref','Action','Parent Community Ref','Parent Community Type','Find Parent By','Existing Parent','Find Person By','Person','Role'],
  'Member Groups': ['Group Link Ref','Action','Parent Community Ref','Parent Community Type','Find Parent By','Existing Parent','Find User Group By','User Group','Role','Evaluation','Remove Members Who Leave Group'],
};
function dropdown(sheet, range, values) {
  sheet.getRange(range).dataValidation = {rule:{type:'list',values}};
}
for (const [name, columns] of Object.entries(headers)) {
  const sheet = workbook.worksheets.add(name);
  sheet.showGridLines = false; sheet.tabColor = '#BC9251';
  const last = String.fromCharCode(64+columns.length);
  sheet.getRange(`A1:${last}101`).format.font = {name:'Arial',size:11,color:'#243746'};
  sheet.getRange(`A1:${last}101`).format.rowHeight = 27;
  sheet.getRange(`A1:${last}101`).format.verticalAlignment = 'center';
  sheet.getRange(`A1:${last}101`).setNumberFormat('@');
  sheet.getRange(`A2:${last}101`).format.fill = '#FFF8E7';
  sheet.getRange(`A1:${last}1`).values = [columns];
  sheet.getRange(`A1:${last}1`).format.fill = '#334D63';
  sheet.getRange(`A1:${last}1`).format.font = {name:'Arial',size:11,bold:true,color:'#FFFFFF'};
  sheet.getRange(`A1:${last}1`).format.wrapText = true;
  sheet.getRange(`A1:${last}1`).format.horizontalAlignment = 'center';
  sheet.getRange(`A1:${last}1`).format.rowHeight = 46;
  const widths = name === 'Communities' ? [22,15,20,20,32,36,55,16,26,23,23] : name === 'Members' ? [22,15,24,24,20,36,23,36,20] : name === 'Member Groups' ? [22,15,24,24,20,36,23,36,20,22,32] : [22,15,24,24,20,36,25,20,36,23,23];
  widths.forEach((width,i)=>sheet.getRangeByIndexes(0,i,101,1).format.columnWidth=width);
  sheet.freezePanes.freezeRows(1);
  sheet.tables.add(`A1:${last}101`, true, name === 'Communities' ? 'CommunityRequests' : name === 'Members' ? 'MemberRequests' : name === 'Member Groups' ? 'GroupRequests' : 'ContentRequests');
  dropdown(sheet,'B2:B101', name === 'Communities' ? ['Create','Update'] : ['Members','Member Groups'].includes(name) ? ['Add'] : ['Add','Remove','Feature']);
  if (name === 'Communities') {
    dropdown(sheet,'C2:C101',['Official','Topic','Category']); dropdown(sheet,'D2:D101',['Name','Number']);
    dropdown(sheet,'H2:H101',visibility); dropdown(sheet,'I2:I101',['Yes','No']);
  } else if (name === 'Members') {
    dropdown(sheet,'D2:D101',['Official','Topic','Category']); dropdown(sheet,'E2:E101',['Name','Number']);
    dropdown(sheet,'G2:G101',['Full Name','Person Number','Email','Username','Person ID']);
    dropdown(sheet,'I2:I101',['Required','Voluntary','Manager']);
  } else if (name === 'Member Groups') {
    dropdown(sheet,'D2:D101',['Official','Topic','Category']); dropdown(sheet,'E2:E101',['Name','Number']);
    dropdown(sheet,'G2:G101',['Name','Number']); dropdown(sheet,'I2:I101',['Required','Voluntary','Manager']);
    dropdown(sheet,'J2:J101',['Once','Continuous']); dropdown(sheet,'K2:K101',['Yes','No']);
  } else {
    dropdown(sheet,'D2:D101',['Official','Topic','Category']); dropdown(sheet,'E2:E101',['Name','Number']);
    dropdown(sheet,'G2:G101',['Learning Item','Course','Self-paced Learning','Learning Path','Specialization','Topic','Official Community','Self-service Community']); dropdown(sheet,'H2:H101',['Name','Number']);
  }
}
const examples = workbook.worksheets.add('Examples'); examples.showGridLines=false;
const sample = [
  ['EXAMPLES ONLY — these rows are not submitted','','','','','','','',''],
  headers.Communities,
  ['COMM-01','Create','Official','','','Welcome Community','A space for learning','Open','No'],
  ['COMM-02','Create','Topic','','','Product Learning','Product learning resources','Open','Yes'],
  ['COMM-03','Update','Category','Number','OLC12345','Product Topics','Updated category description','Closed',''],
  ['','','','','','','','',''],
  headers['Content Links'],
  ['LINK-01','Add','COMM-01','','','','Course','Number','OLC54321'],
  ['LINK-02','Add','COMM-02','','','','Self-paced Learning','Number','DOCUMENT_123'],
  ['LINK-03','Add','COMM-03','','','','Official Community','Number','OFFICIAL_123'],
  ['LINK-04','Remove','','Topic','Number','OLC67890','Course','Number','OLC54321'],
];
sample.push(['LINK-05','Feature','','Official','Number','OLC12345','Course','Number','OLC54321','2026-10-09','2026-10-31'], ['LINK-06','Feature','','Topic','Number','OLC67890','Course','Number','OLC54321','2026-10-09','2026-10-31'], ['LINK-07','Feature','','Category','Number','OLC98765','Topic','Number','OLC67890','2026-10-09','2026-10-31']);
sample[2].push('2026-10-09','2026-10-31');
sample[7].push('2026-10-09','2026-10-31');
sample[4]=['COMM-03','Update','Category','Number','OLC12345','Product Topics','Updated category description','Closed','','2026-10-09','2026-10-31'];
sample.push(headers.Members, ['MEM-01','Add','COMM-02','','','','Person Number','100001','Required'], ['MEM-02','Add','','Category','Number','OLC12345','Full Name','Example Person','Voluntary']);
const groupExampleHeader = sample.length + 1;
sample.push(headers['Member Groups'], ['GRP-01','Add','COMM-02','','','','Name','New Manager Learning Group','Required','Continuous','Yes'], ['GRP-02','Add','','Official','Number','OLC12345','Number','OLC98760','Voluntary','Continuous','No']);
const exampleEnd = sample.length;
examples.getRange(`A1:K${exampleEnd}`).values=sample.map(row=>Array.from({length:11},(_,i)=>row[i]??''));
examples.getRange(`A1:K${exampleEnd}`).format.font={name:'Arial',size:11,color:'#243746'};
examples.getRange(`A1:K${exampleEnd}`).format.columnWidth=26;
examples.getRange(`A1:K${exampleEnd}`).format.rowHeight=48;
examples.getRange(`A1:K${exampleEnd}`).format.wrapText=true;
for (const range of ['A2:K2','A7:K7','A15:I15',`A${groupExampleHeader}:K${groupExampleHeader}`]) { examples.getRange(range).format.fill='#334D63'; examples.getRange(range).format.font={name:'Arial',size:11,bold:true,color:'#FFFFFF'}; }
examples.getRange('A1:K1').merge();
await workbook.recalculate();
console.log((await workbook.inspect({kind:'table',range:"'Member Groups'!A1:K2",include:'values,formulas',tableMaxRows:2,tableMaxCols:11,maxChars:2500})).ndjson);
console.log((await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},summary:'Template formula error scan'})).ndjson);
if (args.includes('--dry-run')) { console.log(JSON.stringify({dryRun:true,sheets:6,inputRows:100})); process.exit(0); }
await fs.mkdir(previewDir,{recursive:true});
for (const [sheetName, range] of [['Start Here',`A1:B${guide.length}`],['Communities','A1:K5'],['Content Links','A1:K5'],['Members','A1:I5'],['Member Groups','A1:K5'],['Examples',`A1:K${exampleEnd}`]]) {
  const rendered=await workbook.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile(path.join(previewDir,`${sheetName.replaceAll(' ','-')}.png`),new Uint8Array(await rendered.arrayBuffer()));
}
if (options) {
  const rendered=await workbook.render({sheetName:'Start Here',range:`A17:B${guide.length}`,scale:1,format:'png'});
  await fs.writeFile(path.join(previewDir,'Visibility.png'),new Uint8Array(await rendered.arrayBuffer()));
}
await fs.mkdir(path.dirname(output),{recursive:true});
await (await SpreadsheetFile.exportXlsx(workbook)).save(output);
await fs.rm(output+'.inspect.ndjson',{force:true});
console.log(JSON.stringify({output,sheets:6,inputRows:100}));
