import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const { values: args } = parseArgs({
  options: {
    references: { type: "string" }, environment: { type: "string" }, "project-id": { type: "string" },
    output: { type: "string" }, "dry-run": { type: "boolean" }, help: { type: "boolean" },
  },
});
if (args.help) {
  console.log("create_workbook.mjs --project-id ID --references FILE --environment ENV --output NEW.xlsx [--dry-run]");
  process.exit(0);
}
if (!args["project-id"] || !args.references || !args.environment || !args.output?.toLowerCase().endsWith(".xlsx")) {
  throw new Error("Select a project, target, current reference snapshot, and a new XLSX output.");
}

const python = process.env.FSCR_PYTHON || "python3";
const runtime = fileURLToPath(new URL("./policy_runtime.py", import.meta.url));
const policy = spawnSync(python, [runtime, "workbook-options", "--references", args.references,
  "--environment", args.environment, "--project-id", args["project-id"], "--output", args.output],
  { encoding: "utf8", maxBuffer: 8_000_000, timeout: 60000 });
if (policy.status !== 0) {
  throw new Error("Verify the project paths and current reference evidence.");
}
const options = JSON.parse(policy.stdout);
if (args["dry-run"]) {
  console.log(JSON.stringify({ businessUnits: options.business_units.length, choices: Object.keys(options.choices).length }));
  process.exit(0);
}

const { Workbook, SpreadsheetFile } = await import(process.env.FSCR_ARTIFACT_TOOL_MODULE || "@oai/artifact-tool");
const workbook = Workbook.create();
const global = workbook.worksheets.add("All Business Units");
const overrides = workbook.worksheets.add("Business Unit Policies");
const reference = workbook.worksheets.add("Reference Values");
const font = { name: "Arial", size: 11 };
const header = {
  fill: "#D0D0D0", font: { ...font, bold: true }, rowHeight: 36,
  verticalAlignment: "center", wrapText: true,
};

function addDropdown(sheet, field, lastRow, sourceColumn, count) {
  const source = `'Reference Values'!$${sourceColumn}$2:$${sourceColumn}$${count + 1}`;
  sheet.getRange(`${field}5:${field}${lastRow}`).dataValidation = {
    rule: { type: "list", formula1: `INDIRECT("${source}")` },
    errorAlert: { style: "stop", title: "Choose a listed value", message: "Use the dropdown or refresh the template." },
  };
}

function entrySheet(sheet, fields, description, instructions, lastRow) {
  const last = fields.length === 2 ? "B" : "C";
  sheet.showGridLines = false;
  sheet.getRange(`A:${last}`).format.columnWidth = 40;
  sheet.getRange(`A1:${last}${lastRow}`).format.font = font;
  for (const [row, text] of [[1, sheet.name], [2, description], [3, instructions]]) {
    sheet.getRange(`A${row}:${last}${row}`).merge();
    sheet.getRange(`A${row}`).values = [[text]];
  }
  sheet.getRange(`A1:${last}1`).format = {
    fill: "#595959", font: { ...font, size: 12, bold: true, color: "#FFFFFF" },
    rowHeight: 28, verticalAlignment: "center",
  };
  sheet.getRange(`A2:${last}3`).format = {
    fill: "#F2F2F2", font, rowHeight: 32, verticalAlignment: "center", wrapText: true,
  };
  sheet.getRange(`A4:${last}4`).values = [fields];
  if (lastRow > 5) {
    sheet.tables.add(`A4:${last}${lastRow}`, true, "BusinessUnitPolicies").style = "TableStyleLight1";
  }
  sheet.getRange(`A4:${last}4`).format = header;
  const entry = sheet.getRange(`A5:${last}${lastRow}`);
  entry.format.rowHeight = 23;
  entry.format.borders = { preset: "all", style: "thin", color: "#B7B7B7" };
  entry.setNumberFormat("@");
  const days = sheet.getRange(`${last}5:${last}${lastRow}`);
  days.setNumberFormat("0");
  days.dataValidation = {
    rule: { type: "whole", operator: "between", formula1: 0, formula2: 2147483647 },
    errorAlert: { style: "stop", title: "Enter whole days", message: "Enter a nonnegative whole number." },
  };
  sheet.freezePanes.freezeRows(4);
}

const enable = "Enable Corporate Card Transaction Age Limit*";
const days = "Corporate Card Transaction Age Limit in Days‡";
const lastPolicyRow = 4 + Math.max(500, options.business_units.length);
entrySheet(global, [enable, days], "Enter the global policy in row 5. Leave it blank to keep the current policy.",
  "* Required for a change. ‡ Enter whole days when enabling the age limit.", 5);
entrySheet(overrides, ["Business Unit*", enable, days],
  "Enter one row per business unit. Units without an override follow the global policy.",
  "* Required. ‡ Enter whole days when enabling. Use Fusion setup to remove an existing override.", lastPolicyRow);

const unitChoices = ["D", "N", "Y"].filter(code => code in options.choices).map(code => options.choices[code]);
const globalChoices = ["N", "Y"].filter(code => code in options.choices).map(code => options.choices[code]);
reference.showGridLines = false;
reference.getRange("A1:C1").values = [["Active Business Units", "Business Unit Choices", "Global Choices"]];
reference.getRange("A1:C1").format = header;
reference.getRange("A:C").format.columnWidth = 40;
for (const [column, values] of [["A", options.business_units], ["B", unitChoices], ["C", globalChoices]]) {
  if (values.some(value => /^\s*=/.test(value))) {
    throw new Error("A target reference label cannot be represented safely as workbook text.");
  }
  const range = reference.getRange(`${column}2:${column}${values.length + 1}`);
  range.setNumberFormat("@");
  range.values = values.map(value => [value]);
}
reference.freezePanes.freezeRows(1);
addDropdown(global, "A", 5, "C", globalChoices.length);
addDropdown(overrides, "A", lastPolicyRow, "A", options.business_units.length);
addDropdown(overrides, "B", lastPolicyRow, "B", unitChoices.length);

const xlsx = await SpreadsheetFile.exportXlsx(workbook);
const publisher = fileURLToPath(new URL("../../scripts/artifact_publication.py", import.meta.url));
const publication = spawnSync(python, [publisher, "--publish-stdin"], {
  input: JSON.stringify({ files: [{ path: args.output, data: Buffer.from(xlsx.data).toString("base64") }] }),
  encoding: "utf8", timeout: 60000,
});
if (publication.status !== 0) {
  throw new Error("Workbook publication failed. Choose a fresh path in the active project.");
}
console.log("Workbook created with current target dropdowns.");
