"use strict";
const fs = require("node:fs/promises");
const { FileBlob, SpreadsheetFile } = require("../../learning-management-common/scripts/learning_spreadsheet.cjs");

async function main() {
  const [source, destination, previewDirectory] = process.argv.slice(2);
  const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(source));
  const summary = await workbook.inspect({ kind: "sheet", include: "id,name" });
  const data = { sheets: summary.ndjson.trim().split("\n").map(line => {
    const name = JSON.parse(line).name;
    return { name, rows: workbook.worksheets.getItem(name).getUsedRange().values };
  }) };
  for (const input of data.sheets) {
    const sheet = workbook.worksheets.getItem(input.name);
    sheet.showGridLines = false;
    const columns = input.rows[0].length;
    const rows = input.rows.map(row => [...row, ...Array(columns - row.length).fill("")]);
    const area = sheet.getRangeByIndexes(0, 0, rows.length, columns);
    area.setNumberFormat("@");
    // Preserve the Core serializer's literal cell types; apply formatting only.
    area.format.rowHeight = 42;
    area.format.wrapText = true;
    area.format.verticalAlignment = "center";
    if (input.name === "Instructions") {
      sheet.getRangeByIndexes(0, 0, rows.length, 1).format.columnWidth = 24;
      sheet.getRangeByIndexes(0, 1, rows.length, 1).format.columnWidth = 100;
      sheet.getRangeByIndexes(0, 0, rows.length, 1).format.font = { bold: true, color: "#263A51" };
      area.format.rowHeight = 50;
    } else {
      area.format.columnWidth = 30;
      sheet.getRangeByIndexes(0, 0, rows.length, 2).format.columnWidth = 21;
      sheet.getRangeByIndexes(1, 0, Math.max(1, rows.length - 1), 2).format.fill = "#EDF1F5";
      sheet.getRangeByIndexes(1, 2, Math.max(1, rows.length - 1), columns - 2).format.fill = "#FFF8E8";
      const header = sheet.getRangeByIndexes(0, 0, 1, columns);
      header.format.fill = "#263A51";
      header.format.font = { bold: true, color: "#FFFFFF" };
      header.format.horizontalAlignment = "center";
      const contactColumn = input.rows[0].indexOf("Contact Person Number");
      if (contactColumn >= 0 && rows.length > 1) {
        // Values remain literal strings; avoid scientific notation in previews.
        sheet.getRangeByIndexes(1, contactColumn, rows.length - 1, 1).setNumberFormat("0");
      }
      // Current descriptions can span many lines in a populated directory.
      if (rows.length > 1) sheet.getRangeByIndexes(1, 0, rows.length - 1, columns).format.autofitRows();
      sheet.freezePanes.freezeRows(1);
      sheet.freezePanes.freezeColumns(2);
    }
  }
  await (await SpreadsheetFile.exportXlsx(workbook)).save(destination);
  if (previewDirectory) {
    await fs.mkdir(previewDirectory, { recursive: true });
    for (const input of data.sheets) {
      const end = String.fromCharCode(64 + input.rows[0].length);
      const image = await workbook.render({ sheetName: input.name, range: `A1:${end}${Math.min(input.rows.length, 10)}`, scale: 1, format: "png" });
      await fs.writeFile(`${previewDirectory}/${input.name.replaceAll(" ", "-")}.png`, new Uint8Array(await image.arrayBuffer()));
    }
  }
}
main().catch(() => { console.error("Populated update workbook generation failed."); process.exitCode = 1; });
