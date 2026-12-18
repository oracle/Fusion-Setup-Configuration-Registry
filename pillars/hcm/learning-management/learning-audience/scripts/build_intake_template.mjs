#!/usr/bin/env node
/**
 * Rebuild the blank Manage User Groups intake asset with ../../learning-management-common/scripts/learning_spreadsheet.cjs.
 * Run in a temporary workspace that links the Codex runtime node_modules.
 * This builder is only for maintainers. Publishing the checked-in template does
 * not require Node.js or the artifact runtime.
 */
import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "../../learning-management-common/scripts/learning_spreadsheet.cjs";

const args = process.argv.slice(2);
if (args.includes("--help")) {
  console.log("Usage: node build_intake_template.mjs --output FILE.xlsx [--preview-dir DIRECTORY]");
  process.exit(0);
}
const options = new Map();
for (let index = 0; index < args.length; index += 2) {
  const key = args[index];
  const value = args[index + 1];
  if (!["--output", "--preview-dir"].includes(key) || !value || options.has(key)) {
    throw new Error("Use --output FILE.xlsx and optionally --preview-dir DIRECTORY.");
  }
  options.set(key, value);
}
if (!options.has("--output") || !options.get("--output").toLowerCase().endsWith(".xlsx")) {
  throw new Error("An explicit --output FILE.xlsx is required.");
}
const outputPath = path.resolve(options.get("--output"));
const previewDir = options.has("--preview-dir") ? path.resolve(options.get("--preview-dir")) : null;
const participantOptions = JSON.parse(await fs.readFile(new URL("./participant_options.json", import.meta.url), "utf8"));
if (participantOptions.lookup_type !== "ORA_WLF_ORG_PER_CRITERIA_TYPE"
    || !Array.isArray(participantOptions.options)
    || participantOptions.options.length !== 6
    || participantOptions.options.some(option => typeof option.label !== "string" || !option.label || option.label.includes(","))
    || new Set(participantOptions.options.map(option => option.label)).size !== participantOptions.options.length) {
  throw new Error("Use the shared, verified six-option participant selection catalog.");
}
const participantLabels = participantOptions.options.map(option => option.label);

const workbook = Workbook.create();
const groups = workbook.worksheets.add("Groups");
const manager = workbook.worksheets.add("Manager");
const participant = workbook.worksheets.add("Participant");
const changes = workbook.worksheets.add("Changes");
const examples = workbook.worksheets.add("Examples");
const instructions = workbook.worksheets.add("Instructions");
const palette = { header: "#334D63", input: "#FFF8E7", text: "#243746", line: "#D7DFE5" };

function inputSheet(sheet, headers, lastRow, widths) {
  sheet.showGridLines = false;
  sheet.tabColor = palette.header;
  const lastColumn = String.fromCharCode(64 + headers.length);
  const area = sheet.getRange(`A1:${lastColumn}${lastRow}`);
  area.format.font = { name: "Arial", size: 11, color: palette.text };
  area.format.verticalAlignment = "center";
  area.format.horizontalAlignment = "left";
  area.format.rowHeight = 25;
  const body = sheet.getRange(`A2:${lastColumn}${lastRow}`);
  body.setNumberFormat("@");
  body.format.fill = palette.input;
  const header = sheet.getRange(`A1:${lastColumn}1`);
  header.values = [headers];
  header.format.fill = palette.header;
  header.format.font = { name: "Arial", size: 11, bold: true, color: "#FFFFFF" };
  header.format.horizontalAlignment = "center";
  header.format.rowHeight = 34;
  header.format.borders = {
    insideVertical: { style: "thin", color: "#FFFFFF" },
    bottom: { style: "thin", color: palette.line },
  };
  widths.forEach((width, column) => {
    sheet.getRangeByIndexes(0, column, lastRow, 1).format.columnWidth = width;
  });
  sheet.freezePanes.freezeRows(1);
}


inputSheet(groups, ["Group Key", "Title", "Description", "Administrator Visibility"], 101, [22, 38, 62, 30]);
const managerHeaders = ["Group Key", "Person ID", "Name", "Person Number", "Work Email", "Username"];
const participantHeaders = ["Group Key", "Selection Method", "Details"];
inputSheet(manager, managerHeaders, 501, [22, 28, 38, 24, 44, 32]);
inputSheet(participant, participantHeaders, 501, [22, 45, 85]);
function dropdown(sheet, range, values) {
  sheet.getRange(range).dataValidation = {
    rule: { type: "list", values },
    errorAlert: { style: "stop", title: "Choose an option", message: "Select a value from the dropdown list." },
  };
}
inputSheet(changes, ["Action", "Group Identifier Type", "Group Identifier", "Role", "Person Identifier Type", "Person", "Criterion ID", "Selection Method", "Details"], 101, [18,28,28,22,28,38,28,45,65]);
dropdown(changes, "H2:H101", participantLabels);
dropdown(changes, "A2:A101", ["Add", "Remove"]);
dropdown(changes, "B2:B101", ["Group Number", "Group ID"]);
dropdown(changes, "D2:D101", ["Manager", "Participant"]);
dropdown(changes, "E2:E101", ["Person ID", "Name", "Person Number", "Work Email", "Username"]);
dropdown(groups, "D2:D101", ["Open", "Private"]);
dropdown(participant, "B2:B501", participantLabels);
manager.getRange("B2:F501").conditionalFormats.addCustom(
  'AND(COUNTA($A2:$F2)>0,COUNTA($B2:$F2)=0)',
  { fill: "#FCE4D6", font: { color: "#9C0006" } });
participant.getRange("C2:C501").format.wrapText = true;
participant.getRange("B2:C501").conditionalFormats.addCustom(
  'AND(COUNTA($A2:$C2)>0,OR($B2="",$C2=""))',
  { fill: "#FCE4D6", font: { color: "#9C0006" } });
instructions.showGridLines = false;
instructions.getRange("A1:B32").format.font = {name:"Arial",size:11,color:palette.text};
instructions.getRange("A1:A32").format.columnWidth = 32;
instructions.getRange("B1:B32").format.columnWidth = 106;
instructions.getRange("A2").values = [["Manage User Groups — filling guide"]];
instructions.getRange("A2").format.font = {name:"Arial",size:15,bold:true};
const guidance = [
 ["Existing group changes", "Use Changes for Add/Remove manager or participant criteria. Supply the existing Group Number or Group ID, not a new Group Key. Leave creation sheets empty for a change-only request; submit creation and changes separately."],
 ["Participant rule details", "Creation: Person Number List and Person Work Email List each create one list rule and one attachment after identity validation. Supply entries inline or by file reference. Changes-tab list additions retain individual Person criteria. Filtered-list Details contains existing names separated by commas; Analysis Details contains the exact report name. Filtered-list source mapping requires live validation."],
 ["Add a person criterion", "Choose Add and Manager/Participant, choose the person's identifier type and fill Person. Leave Criterion ID blank. The skill resolves identities and checks duplicates on the selected environment."],
 ["Remove a criterion", "Choose Remove and the exact role. Supply either a person with identifier type, or Criterion ID. The skill resolves the criterion under that group and role. Manager removal must leave at least one manager."],
 ["Supported changes", "For participant additions, choose Selection Method. Person uses typed Person fields; lists and Analysis use Details. Managers use only typed Person fields. Remove non-person rules by Criterion ID. Whole-group deletion and in-place criterion updates are not offered. Technical URL keys are resolved by the skill. Every change requires live validation and Data Loader approval."],
 ["Groups", "Enter one group per row. Group Key and Title are required. Description is optional; Administrator Visibility defaults to Open when blank."],
 ["Link the sheets", "Use the same exact Group Key on Groups, Manager and Participant. Sort whole rows and update related rows if you change a key."],
 ["Manager", "Enter at least one manager per new group. Fill one or more identity columns per row: Person ID, Name, Person Number, Work Email or Username. No role or selection-method dropdown is needed."],
 ["Name", "Full or partial text searches candidates. Explicitly select the intended candidate even for a single result; the selected Person ID is then verified."],
 ["Other manager identifiers", "Person ID, Person Number, Work Email and Username use their separate lookup routes. Try populated columns left to right. Continue only on no match; stop at the first verified match. Later columns are not checked. Errors or name candidates pause resolution."],
 ["Participant", "Optional. Select a participant rule in Selection Method and enter its value in Details. Role is determined by the sheet."],
 ["Person", "Enter one person's name, ID, person number, work email or username. Its identifier type must be established before lookup; numeric IDs and person numbers are not guessed."],
 ["Person number list", "Enter person numbers separated by newlines, commas or semicolons, or file:<exact filename> and attach that file in chat."],
 ["Person work email list", "Enter work emails separated by newlines, commas or semicolons, or file:<exact filename> and attach that file in chat."],
 ["Attachments", "Use UTF-8 TXT (one value per line) or one-column CSV/XLSX headed Person Number or Work Email. XLSX needs one sheet, text identifiers and no formulas. Limit: 10 MiB/file and 10,000 expanded people."],
 ["Filtered lists", "For Worker assignments filtered list or Learning assignments filtered list, enter existing list names separated by commas. Each name creates its own rule; Rule Name is derived from the matched Name."],
 ["Analysis report criteria", "Enter the exact analysis report name in Details. It becomes reportName; do not enter a report URL or invent an ID."],
 ["Text and blank rows", "Keep identifiers as text to preserve leading zeros and long IDs. Leave unused rows blank. No formulas. Empty list entries and duplicate resolved people require correction."],
 ["Examples", "Examples is reference only and never imported. Copy desired rows into matching input sheets, replace all synthetic values and keep Group Key links consistent. Editing Examples alone does not add groups."],
 ["Return", "Save and return the .xlsx with any referenced attachments. People and rules must be resolved before the exact-load preview and approval; completing this workbook does not create Fusion records."],
 ["Legacy workbooks", "Earlier Groups/Members workbooks remain readable. Do not combine Members with the new Manager/Participant layout."],
 ["Choice source", `Participant choices were verified from Fusion on ${participantOptions.captured_on}. They do not establish rule identities or permissions.`],
];
instructions.getRange(`A4:B${guidance.length+3}`).values = guidance;
instructions.getRange(`A4:B${guidance.length+3}`).format.wrapText = true;
instructions.getRange(`A4:B${guidance.length+3}`).format.rowHeight = 66;
instructions.getRange(`A4:A${guidance.length+3}`).format.font = {name:"Arial",size:11,bold:true};
examples.showGridLines = false;
examples.getRange("A2").values = [["Examples — reference only, not imported"]];
examples.getRange("A2").format.font = {name:"Arial",size:15,bold:true};
[24,40,48,32,45,35].forEach((width,i)=>examples.getRangeByIndexes(0,i,30,1).format.columnWidth=width);
function exampleTable(row, title, headers, rows) {
 examples.getRangeByIndexes(row-1,0,1,1).values = [[title]];
 examples.getRangeByIndexes(row-1,0,1,1).format.font = {name:"Arial",size:12,bold:true};
 const range = examples.getRangeByIndexes(row,0,rows.length+1,headers.length);
 range.setNumberFormat("@"); range.values = [headers,...rows];
 range.format.font = {name:"Arial",size:11};range.format.wrapText=true;range.format.rowHeight=45;
 examples.getRangeByIndexes(row,0,1,headers.length).format={fill:palette.header,font:{name:"Arial",size:11,bold:true,color:"#FFFFFF"}};
}
exampleTable(4,"Groups: choose your own key and title",["Group Key","Title","Description","Administrator Visibility"],[
 ["sample-group","Sample Learning Group","Replace this sample description","Open"]]);
exampleTable(8,"Manager: each row demonstrates a different identity column",managerHeaders,[
 ["sample-group","100001","","","alex@example.invalid","alex.example"],
 ["sample-group","","Alex Example","","",""],
 ["sample-group","","","PN00123","",""],
 ["sample-group","","","","alex@example.invalid",""],
 ["sample-group","","","","","alex.example"]]);
exampleTable(16,"Participant: examples of supported selection rules",participantHeaders,[
 ["sample-group","Person","Alex Example"],
 ["sample-group","Person number list","000123;000456"],
 ["sample-group","Person work email list","alex@example.invalid;sam@example.invalid"],
 ["sample-group","Worker assignments filtered list","Sample Worker List"],
 ["sample-group","Learning assignments filtered list","Sample Learning List"],
 ["sample-group","Analysis report criteria","Sample Analysis Report"]]);
examples.getRange("A25").values=[["All values are synthetic. Copy only the rows you need; replace identities with real target references."]];
examples.getRange("A26").values=[["Multiple identifiers may share a manager row: no-match Person ID → matching email → stop; Username is not checked."]];
examples.getRange("A27").values=[["For a file list, replace Details with file:people.csv and attach that exact file in chat."]];
exampleTable(30,"Changes: participant rule additions (reference only)",["Action","Group Identifier Type","Group Identifier","Role","Person Identifier Type","Person","Criterion ID","Selection Method","Details"],[
 ["Add","Group Number","GROUP_EXAMPLE","Participant","","","","Worker assignments filtered list","Sample Worker List"],
 ["Add","Group Number","GROUP_EXAMPLE","Participant","","","","Analysis report criteria","Sample Analysis Report"]]);
examples.getRange("G1:I34").format.columnWidth=36;
workbook.recalculate();
for (const [sheetName,range] of [["Groups","A1:D3"],["Manager","A1:F3"],["Participant","A1:C3"],["Changes","A1:I3"],["Examples","A4:F23"]]) {
 console.log((await workbook.inspect({kind:"table",range:`${sheetName}!${range}`,include:"values,formulas",tableMaxRows:20,tableMaxCols:6,maxChars:1800})).ndjson);
}
console.log((await workbook.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",options:{useRegex:true,maxResults:30}})).ndjson);
if(previewDir){
 await fs.mkdir(previewDir,{recursive:true});
 for(const [sheetName,range] of [["Groups","A1:D7"],["Manager","A1:F7"],["Participant","A1:C7"],["Changes","A1:I7"],["Instructions","A1:B25"],["Examples","A1:I34"]]){
  const image=await workbook.render({sheetName,range,scale:1,format:"png"});
  await fs.writeFile(path.join(previewDir,`${sheetName.toLowerCase()}.png`),new Uint8Array(await image.arrayBuffer()));
 }
}
await fs.mkdir(path.dirname(outputPath),{recursive:true});
await(await SpreadsheetFile.exportXlsx(workbook)).save(outputPath);
await fs.rm(`${outputPath}.inspect.ndjson`,{force:true});
console.log(JSON.stringify({output:outputPath,sheets:["Groups","Manager","Participant","Changes","Examples","Instructions"],previewDir}));
