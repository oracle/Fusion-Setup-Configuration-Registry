import fs from 'node:fs/promises';
import path from 'node:path';

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === '--help') {
  console.log('Usage: node build_cap_user_template.mjs --output-dir DIR [--preview-dir DIR]');
  process.exit(0);
}
const options = {};
for (let i = 0; i < args.length; i += 2) {
  if (!['--output-dir', '--preview-dir'].includes(args[i]) || !args[i + 1] || args[i + 1].startsWith('--') || options[args[i]]) {
    throw new Error('Expected --output-dir DIR [--preview-dir DIR]; use --help.');
  }
  options[args[i]] = path.resolve(args[i + 1]);
}
if (!options['--output-dir']) throw new Error('--output-dir is required.');
const out = options['--output-dir'];
const preview = options['--preview-dir'];
const { Workbook, SpreadsheetFile } = await import('../../../learning-management-common/scripts/learning_spreadsheet.cjs');
await fs.mkdir(out, { recursive: true });
if (preview) await fs.mkdir(preview, { recursive: true });
const wb = Workbook.create();
const main = wb.worksheets.add('Catalog Administration Profiles');
const criteria = wb.worksheets.add('Contributor Criteria');
const example = wb.worksheets.add('Example - do not import');
const info = wb.worksheets.add('Template Info');
const headers = ['Catalog Administration Profile Name', 'Description', 'Visibility', 'Contributors', 'Profile Reference'];
for (const sheet of [main, example]) {
  sheet.showGridLines = false;
  sheet.getRange('A1:E51').format.font = {name:'Arial',size:11,color:'#172B4D'};
  sheet.getRange('A1:E51').format.verticalAlignment = 'center';
  sheet.getRange('A1:E51').setNumberFormat('@');
  for (const [col,width] of [['A',280],['B',330],['C',190],['D',240],['E',200]]) {
    sheet.getRange(`${col}1:${col}51`).format.columnWidthPx = width;
  }
  sheet.getRange('A1:E1').values = [headers];
  sheet.getRange('A1:E1').format = {fill:'#243E59',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center',rowHeight:36};
  sheet.getRange('A2:E51').format.wrapText = true;
  sheet.getRange('A2:E51').format.rowHeight = 30;
}
main.freezePanes.freezeRows(1);
main.getRange('A2:E51').format.fill = '#FFF9E8';
main.getRange('D2:D51').format.fill = '#EEF2F6';
main.getRange('C2:C51').dataValidation = {rule:{type:'list',values:['Everyone','Contributors only']}};
example.getRange('A2:E2').values = [['Example: Product Training','Product learning content managed by the product team.','Contributors only','','product-training']];
example.getRange('A2:D2').format.fill = '#EEF2F6';
example.getRange('A2:D2').format.rowHeight = 48;
example.getRange('A4').values = [['EXAMPLE ONLY — do not create or upload this row.']];
example.getRange('A4').format.font = {name:'Arial',size:11,bold:true,color:'#9C4221'};
example.getRange('A6:E6').values = [['Enter the CAP name. One profile per input row.','Describe the content or purpose of the CAP.','Choose Everyone or Contributors only from the dropdown.','Leave blank in version 2. Use Contributor Criteria for nominations.','Choose a unique text label. Repeat it on each related criterion row.']];
example.getRange('A6:D6').format.rowHeight = 75;
example.getRange('A8:E8').values = [['Complete the profile sheet and optional Contributor Criteria sheet.','The template is optional; reviewed chat input uses the same rules.','Visibility applies to catalog administrators, subject to their permissions.','Contributor addition is reviewed separately after CAP creation.','Keep references unchanged when sorting rows. Up to 50 profiles and 50 criteria.']];
example.getRange('A8:D8').format.rowHeight = 65;
example.getRange('A6:E6').format.rowHeight = 85;
example.getRange('A8:E8').format.rowHeight = 85;
const criterionHeaders=['Criterion Reference','Profile Reference','Criterion Type','Selector Kind','Selector Value'];
criteria.showGridLines=false;
criteria.getRange('A1:E51').format.font={name:'Arial',size:11,color:'#172B4D'};
criteria.getRange('A1:E51').setNumberFormat('@');
criteria.getRange('A1:E51').format.verticalAlignment='center';
criteria.getRange('A1:E51').format.wrapText=true;
for (const [col,width] of [['A',200],['B',200],['C',240],['D',180],['E',340]]) criteria.getRange(`${col}1:${col}51`).format.columnWidthPx=width;
criteria.getRange('A1:E1').values=[criterionHeaders];
criteria.getRange('A1:E1').format={fill:'#243E59',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center',rowHeight:36};
criteria.getRange('A2:E51').format.fill='#FFF9E8';
criteria.getRange('A2:E51').format.rowHeight=30;
criteria.freezePanes.freezeRows(1);
criteria.getRange('C2:C51').dataValidation={rule:{type:'list',values:['individual','person_number_file','work_email_file','worker_assignment_filter','learning_assignment_filter','analysis_report','manager_hierarchy','user_group','directs']}};
criteria.getRange('D2:D51').dataValidation={rule:{type:'list',values:['person_id','person_number','full_name','partial_name','work_email','private_file','name','number','id','path']}};
example.getRange('A11:E11').values=[criterionHeaders];
example.getRange('A11:E11').format={fill:'#243E59',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:36};
example.getRange('A12:E12').values=[['person-1','product-training','individual','person_number','PN000123']];
example.getRange('A14:E14').values=[['Give every criterion a unique reference.','Use an exact Profile Reference from the profile sheet.','Individual people use person ID, person number or name.','File criteria use private_file. The value is a reviewed file reference.','Other types are captured for review; selection does not enable unsupported operations.']];
example.getRange('A14:E14').format.rowHeight=95;
info.showGridLines=false;
info.getRange('A1:B1').setNumberFormat('@');
info.getRange('A1:B1').values=[['CAP Intake Version','2']];
info.getRange('A1:B1').format.font={name:'Arial',size:11,color:'#172B4D'};
info.getRange('A1:A1').format.columnWidthPx=220;
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Example - do not import'!A1:D8",include:'values,formulas',tableMaxRows:8,tableMaxCols:4,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A',options:{useRegex:true,maxResults:20},maxChars:300})).ndjson);
if (preview) for (const [sheetName,file] of [[main.name,'input'],[criteria.name,'criteria'],[example.name,'example']]) {
  const png = await wb.render({sheetName,range:sheetName===example.name?'A1:E14':'A1:E9',scale:1,format:'png'});
  await fs.writeFile(`${preview}/${file}.png`,new Uint8Array(await png.arrayBuffer()));
}
const xlsx = await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(`${out}/catalog-administration-profiles-template.xlsx`);
