"use strict";
// Describe/registration review artifact; no Fusion calls or data-load authorization.
const fs = require('node:fs/promises');
const path = require('node:path');
const { Workbook, SpreadsheetFile } = require('../../learning-management-common/scripts/learning_spreadsheet.cjs');
async function main() {
  if (process.argv[2] === '--help') {
    console.log('event_field_coverage_report.cjs <coverage-spec.json> <output.xlsx>'); return;
  }
  const spec = JSON.parse(await fs.readFile(process.argv[2], 'utf8'));
  const wb = Workbook.create();
  for (const source of spec.sheets) {
    const sheet = wb.worksheets.add(source.title);
    sheet.showGridLines = false;
    const count = source.headers.length;
    sheet.getRangeByIndexes(0,0,source.rows.length+1,count).values = [source.headers,...source.rows];
    const area = sheet.getRangeByIndexes(0,0,source.rows.length+1,count);
    area.format = {font:{name:'Arial',size:10},wrapText:true,verticalAlignment:'center',rowHeight:60};
    sheet.getRangeByIndexes(0,0,1,count).format = {fill:'#243746',font:{bold:true,color:'#FFFFFF'},rowHeight:34};
    for(let i=0;i<count;i++) sheet.getRangeByIndexes(0,i,source.rows.length+1,1).format.columnWidth=source.widths[i];
    sheet.freezePanes.freezeRows(1);
    sheet.freezePanes.freezeColumns(1);
    const img = await wb.render({sheetName:source.title,range:source.preview,scale:1,format:'png'});
    await fs.mkdir(path.dirname(process.argv[3]),{recursive:true});
    await fs.writeFile(process.argv[3]+'.'+source.title+'.png',new Uint8Array(await img.arrayBuffer()));
  }
  wb.recalculate();
  console.log((await wb.inspect({kind:'table',range:'REST Fields!A1:D5',tableMaxRows:5,tableMaxCols:4,maxChars:1500})).ndjson);
  await (await SpreadsheetFile.exportXlsx(wb)).save(process.argv[3]);
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
