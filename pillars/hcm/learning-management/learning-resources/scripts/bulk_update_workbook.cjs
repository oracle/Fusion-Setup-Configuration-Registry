"use strict";

// Formatting only. Core owns initial serialization and Python owns strict intake.
const fs = require("node:fs/promises");
const path = require("node:path");
const { FileBlob, SpreadsheetFile } = require("../../learning-management-common/scripts/learning_spreadsheet.cjs");

async function main() {
  const [source, destination, previewDirectory] = process.argv.slice(2);
  if (!source || !destination) throw new Error("Use source.xlsx destination.xlsx [preview-directory]");
  const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(source));
  const summary = await workbook.inspect({ kind: "sheet", include: "id,name" });
  const names = summary.ndjson.trim().split("\n").map(line => JSON.parse(line).name);
  for (const name of names) {
    const sheet = workbook.worksheets.getItem(name);
    sheet.showGridLines = false;
    if (name === "Instructions") {
      const area = sheet.getUsedRange();
      area.format.columnWidth = 100;
      area.format.wrapText = true;
      area.format.rowHeight = 34;
      area.format.verticalAlignment = "center";
    } else {
      const columns = sheet.getUsedRange().values[0].length;
      const header = sheet.getRangeByIndexes(0, 0, 1, columns);
      header.format.fill = "#263A51";
      header.format.font = { bold: true, color: "#FFFFFF" };
      header.format.wrapText = true;
      header.format.rowHeight = 40;
      header.format.verticalAlignment = "center";
      header.format.horizontalAlignment = "center";
      for (let col = 0; col < columns; col++) {
        sheet.getRangeByIndexes(0, col, 21, 1).format.columnWidth = col < 2 ? 22 : col % 2 === 0 ? 20 : 29;
      }
      const inputs = sheet.getRangeByIndexes(1, 0, 20, columns);
      inputs.format.fill = "#FFF8E8";
      inputs.setNumberFormat("@");
      inputs.format.rowHeight = 22;
      sheet.freezePanes.freezeRows(1);
      sheet.freezePanes.freezeColumns(2);
    }
  }
  await (await SpreadsheetFile.exportXlsx(workbook)).save(destination);
  if (previewDirectory) {
    await fs.mkdir(previewDirectory, { recursive: true });
    for (const name of names) {
      const columns = name === "Instructions" ? 1 : workbook.worksheets.getItem(name).getUsedRange().values[0].length;
      const end = String.fromCharCode(64 + columns);
      const image = await workbook.render({ sheetName: name, range: `A1:${end}${name === "Instructions" ? 8 : 5}`, scale: 1, format: "png" });
      await fs.writeFile(path.join(previewDirectory, name.replaceAll(" ", "-") + ".png"), new Uint8Array(await image.arrayBuffer()));
    }
  }
}
main().catch(() => { console.error("Bulk workbook formatting failed; original input retained."); process.exitCode = 1; });
