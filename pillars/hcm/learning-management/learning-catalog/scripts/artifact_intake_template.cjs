"use strict";
// Business intake only. Does not generate transport records or submit a load.
const fs = require('node:fs/promises');
const path = require('node:path');
const { Workbook, SpreadsheetFile } = require('../../learning-management-common/scripts/learning_spreadsheet.cjs');
function column(index) {
  let result=''; let n=index+1;
  while(n) { n--; result=String.fromCharCode(65+n%26)+result; n=Math.floor(n/26); }
  return result;
}

async function main() {
  if (process.argv[2] === '--help') {
    console.log('artifact_intake_template.cjs <spec.json> <output.xlsx> [--render]');
    return;
  }
  const spec = JSON.parse(await fs.readFile(process.argv[2], 'utf8'));
  const output = process.argv[3];
  const wb = Workbook.create();
  const colors = {Required:'#FCE4D6', Dependent:'#FFF2CC', Optional:'#E8EDF2'};
  for (const source of spec.sheets) {
    const sheet = wb.worksheets.add(source.title);
    sheet.showGridLines = false;
    const count = source.fields.length;
    sheet.getRangeByIndexes(0, 0, 3, count).values = [
      source.fields.map(f => f.name), source.fields.map(f => f.requirement + (f.dependsOn ? '\nDepends on: '+f.dependsOn : '')),
      source.fields.map(f => f.guidance),
    ];
    if (source.values?.length) {
      sheet.getRangeByIndexes(3,0,source.values.length,count).values = source.values;
    }
    const area = sheet.getRangeByIndexes(0, 0, spec.rows+3, count);
    area.format.font = {name:'Arial',size:10};
    area.format.columnWidth = 28;
    area.format.verticalAlignment = 'center';
    sheet.getRangeByIndexes(0,0,1,count).format = {fill:'#243746',font:{bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:42};
    sheet.getRangeByIndexes(1,0,1,count).format = {rowHeight:80,wrapText:true,font:{bold:true,size:10}};
    sheet.getRangeByIndexes(2,0,1,count).format = {wrapText:true,rowHeight:112,font:{color:'#425466'}};
    for (let i=0;i<count;i++) {
      const f = source.fields[i];
      sheet.getRangeByIndexes(1,i,1,1).format.fill = colors[f.requirement];
      const input = sheet.getRangeByIndexes(3,i,spec.rows,1);
      input.format.fill = '#F4F8FC';
      input.format.wrapText = true;
      input.format.rowHeight = 42;
      const integer = ['Minimum Capacity','Maximum Capacity','Waitlist Maximum','Waitlist Cutoff Days','Minimum Attendance','Expected Effort (seconds)'].includes(f.name);
      input.setNumberFormat(integer ? '0' : '@');
      if(integer) input.dataValidation={rule:{type:'whole',operator:'greaterThanOrEqual',formula1:f.name==='Maximum Capacity'?1:0}};
      if (f.choices.length) input.dataValidation = {rule:{type:'list',values:f.choices}};
      if (f.listFormula) input.dataValidation = {rule:{type:'list',formula1:f.listFormula}};
      if (f.requirement === 'Required') {
        let col = ''; let n=i+1;
        while (n) { n--; col=String.fromCharCode(65+n%26)+col; n=Math.floor(n/26); }
        input.conditionalFormats.add('expression', {formula:`AND($A4<>"",${col}4="")`,format:{fill:'#FCE4D6'}});
      }
    }
    for(let i=0;i<count;i++) {
      const f=source.fields[i], input=sheet.getRangeByIndexes(3,i,spec.rows,1);
      if(f.requiredWhen?.length) {
        const conditions=f.requiredWhen.map(([name,values])=>{
          const index=source.fields.findIndex(x=>x.name===name);
          if(index<0) throw new Error('Missing dependency field '+name);
          const cell='$'+column(index)+'4';
          return values ? 'OR('+values.map(v=>cell+'="'+v.replaceAll('"','""')+'"').join(',')+')' : cell+'<>""';
        });
        input.conditionalFormats.add('expression',{formula:`AND($A4<>"",${conditions.join(',')},${column(i)}4="")`,format:{fill:'#FFF2CC',font:{color:'#9C5700'}}});
      }
      if(source.title==='Events' && f.name==='Title') {
        input.conditionalFormats.add('expression',{formula:`AND(A4<>"",COUNTIFS($A$4:$A$${spec.rows+3},A4)>1)`,format:{fill:'#FCE4D6'}});
      }
    }
    sheet.freezePanes.freezeRows(3);
    sheet.freezePanes.freezeColumns(1);
  }
  const instructions = wb.worksheets.add('Instructions');
  instructions.showGridLines=false;
  instructions.getRangeByIndexes(0,0,spec.instructions.length+1,2).values = [['Topic','Guidance'],...spec.instructions];
  instructions.getRangeByIndexes(0,0,spec.instructions.length+1,2).format = {font:{name:'Arial',size:10},wrapText:true,rowHeight:42,verticalAlignment:'center'};
  instructions.getRange('A:A').format.columnWidth=24;
  instructions.getRange('B:B').format.columnWidth=100;
  instructions.getRange('A1:B1').format={fill:'#243746',font:{bold:true,color:'#FFFFFF'},rowHeight:28};
  wb.recalculate();
  await fs.mkdir(path.dirname(output),{recursive:true});
  const inspectionSheet=spec.sheets.some(s=>s.title==='Activities')?'Activities':spec.sheets[0].title;
  console.log((await wb.inspect({kind:'table',range:`'${inspectionSheet}'!A1:D3`,tableMaxRows:3,tableMaxCols:4,maxChars:1000})).ndjson);
  if (process.argv.includes('--render')) {
    for (const s of [...spec.sheets,{title:'Instructions'}]) {
      const range=s.title==='Instructions'?'A1:B14':`A1:${column(Math.min(s.fields.length-1,4))}6`;
      const img=await wb.render({sheetName:s.title,range,scale:1,format:'png'});
      await fs.writeFile(output+'.'+s.title+'.png', new Uint8Array(await img.arrayBuffer()));
    }
  }
  await (await SpreadsheetFile.exportXlsx(wb)).save(output);
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
