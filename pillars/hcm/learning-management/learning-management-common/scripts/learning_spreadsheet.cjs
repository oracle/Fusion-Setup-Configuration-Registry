"use strict";

// Learning intake templates: retain their field plans, with external open-source
// XLSX serialization and optional PNG previews. No Fusion operations occur here.
const fs = require("node:fs/promises");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const worker = path.join(__dirname, "learning_spreadsheet_worker.py");

function column(index) {
  let result = "";
  for (let value = index + 1; value; value = Math.floor((value - 1) / 26)) {
    result = String.fromCharCode(65 + (value - 1) % 26) + result;
  }
  return result;
}
function coordinates(address, sheet) {
  const match = /^([A-Z]+)([1-9]\d*)?(?::([A-Z]+)([1-9]\d*)?)?$/i.exec(address.replaceAll("$", ""));
  if (!match) throw new Error("Unsupported Learning template range: " + address);
  const index = letters => [...letters.toUpperCase()].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0) - 1;
  const result = [match[2] ? Number(match[2]) - 1 : 0, index(match[1]),
    match[4] ? Number(match[4]) - 1 : match[2] ? Number(match[2]) - 1 : Math.max(0, sheet.rows.length - 1), index(match[3] || match[1])];
  if (result[2] < result[0] || result[3] < result[1] || result[2] >= 10000 || result[3] >= 256) throw new Error("Learning template range exceeds bounds");
  return result;
}
function bridge(command, payload) {
  const executable = process.env.LEARNING_SPREADSHEET_PYTHON || (process.env.VIRTUAL_ENV
    ? path.join(process.env.VIRTUAL_ENV, process.platform === "win32" ? "Scripts/python.exe" : "bin/python") : "python3");
  const result = spawnSync(executable, [worker], { input: JSON.stringify({command, ...payload}),
    encoding: "utf8", maxBuffer: 64 * 1024 * 1024, timeout: 60000, windowsHide: true });
  if (result.error || result.status !== 0) throw new Error("Learning workbook conversion failed: " +
    (result.error?.message || result.stderr.trim() || "worker failed"));
  return JSON.parse(result.stdout);
}
function formatting(range, keys = []) {
  return new Proxy({}, {
    get(_target, key) {
      if (key === "autofitRows") return () => range.sheet.operations.push({kind:"autofit", range:range.address});
      return formatting(range, [...keys, key]);
    },
    set(_target, key, value) {
      range.sheet.operations.push({kind:"format", range:range.address, keys:[...keys, key], value});
      return true;
    }
  });
}
class Range {
  constructor(sheet, address) { this.sheet = sheet; this.address = address; }
  get values() {
    const [r0,c0,r1,c1] = coordinates(this.address, this.sheet);
    return Array.from({length:r1-r0+1}, (_,r) => Array.from({length:c1-c0+1}, (_,c) => this.sheet.rows[r0+r]?.[c0+c] ?? null));
  }
  set values(rows) {
    if (!Array.isArray(rows) || rows.length > 10000) throw new Error("Invalid Learning template rows");
    const [r0,c0] = coordinates(this.address, this.sheet);
    rows.forEach((row,r) => {
      if (!Array.isArray(row) || c0 + row.length > 256 || r0 + rows.length > 10000) throw new Error("Invalid Learning template dimensions");
      this.sheet.rows[r0+r] ||= [];
      row.forEach((value,c) => { this.sheet.rows[r0+r][c0+c] = value; });
    });
    this.sheet.operations.push({kind:"values", range:this.address, values:rows});
  }
  get format() { return formatting(this); }
  set format(value) { this.sheet.operations.push({kind:"format", range:this.address, keys:[], value}); }
  setNumberFormat(value) { this.format.numberFormat = value; }
  set dataValidation(value) { this.sheet.operations.push({kind:"validation", range:this.address, value}); }
  get conditionalFormats() {
    return { addCustom:(formula, format) => this.sheet.operations.push({kind:"conditional",range:this.address,formula,format}),
      add:(type, rule) => {
        if (type !== "expression") throw new Error("Unsupported Learning conditional format");
        this.sheet.operations.push({kind:"conditional",range:this.address,...rule});
      } };
  }
  merge() { this.sheet.operations.push({kind:"merge",range:this.address}); }
  clear() {
    const [r0,c0,r1,c1] = coordinates(this.address,this.sheet);
    for(let r=r0;r<=r1;r++) for(let c=c0;c<=c1;c++) if(this.sheet.rows[r]) this.sheet.rows[r][c]=null;
    this.sheet.operations.push({kind:"clear",range:this.address});
  }
}
class Sheet {
  constructor(name, rows = []) { this.name = name; this.rows = rows; this.operations = []; this.showGridLines = true; this.tablePlans = []; this.frozenRows=0; this.frozenColumns=0; }
  getRange(address) { coordinates(address, this); return new Range(this,address); }
  getRangeByIndexes(row,col,rows,cols) {
    if (![row,col,rows,cols].every(Number.isInteger) || row<0 || col<0 || rows<1 || cols<1 || row+rows>10000 || col+cols>256) throw new Error("Learning template range exceeds bounds");
    return this.getRange(`${column(col)}${row+1}:${column(col+cols-1)}${row+rows}`);
  }
  getUsedRange() { return this.getRangeByIndexes(0,0,Math.max(1,this.rows.length),Math.max(1,...this.rows.map(row=>row?.length||0))); }
  get freezePanes() { return {freezeRows:n=>{this.frozenRows=n;},freezeColumns:n=>{this.frozenColumns=n;}}; }
  get tables() { return {add:(range,headers,name)=>{const plan={range,headers,name};this.tablePlans.push(plan);return plan;}}; }
}
class LearningWorkbook {
  constructor() { this.sheets=[]; this.source=null; }
  static create() { return new LearningWorkbook(); }
  get worksheets() { return {items:this.sheets, add:name=>{
    if (this.sheets.some(s=>s.name===name) || typeof name!=="string" || !name || name.length>31) throw new Error("Invalid or duplicate Learning worksheet");
    const sheet=new Sheet(name);this.sheets.push(sheet);return sheet;
  },getItem:name=>{const sheet=this.sheets.find(s=>s.name===name);if(!sheet)throw new Error("Missing worksheet: "+name);return sheet;}}; }
  recalculate() { /* Intake workbooks contain literal values; no formulas execute. */ }
  async inspect(options) {
    if(options.kind==="sheet")return {ndjson:this.sheets.map((s,i)=>JSON.stringify({id:i+1,name:s.name})).join("\n")};
    if(options.kind==="match") {
      const expression=new RegExp(options.searchTerm,options.options?.useRegex?"":"i");const matches=[];
      for(const s of this.sheets) for(const [r,row] of s.rows.entries()) for(const [c,value] of (row||[]).entries())
        if(value!=null&&expression.test(String(value)))matches.push({sheet:s.name,cell:column(c)+(r+1),value});
      return {ndjson:JSON.stringify({matches:matches.slice(0,options.options?.maxResults||30)})};
    }
    const separator=options.range.lastIndexOf("!"); const name=options.range.slice(0,separator).replace(/^'|'$/g,"").replaceAll("''", "'");
    const range=this.worksheets.getItem(name).getRange(options.range.slice(separator+1));
    return {ndjson:JSON.stringify({sheet:name,range:range.address,values:range.values.slice(0,options.tableMaxRows||20).map(row=>row.slice(0,options.tableMaxCols||20))})};
  }
  async render(options) {
    if(options.format && options.format!=="png")throw new Error("Learning previews use PNG");
    const {createCanvas}=require("@napi-rs/canvas"); const sheet=this.worksheets.getItem(options.sheetName);
    const [r0,c0,r1,c1]=coordinates(options.range||sheet.getUsedRange().address,sheet);
    const widths=Array(c1-c0+1).fill(160),heights=Array(r1-r0+1).fill(32),fills=new Map(),fonts=new Map();
    for(const op of sheet.operations.filter(o=>o.kind==="format")) {
      const [a,b,c,d]=coordinates(op.range,sheet);let style=op.value;
      for(const key of [...op.keys].reverse())style={[key]:style};
      for(let col=Math.max(c0,b);col<=Math.min(c1,d);col++) {
        if(style.columnWidth!=null)widths[col-c0]=Math.max(40,Math.min(900,style.columnWidth*7));
        if(style.columnWidthPx!=null)widths[col-c0]=Math.max(40,Math.min(900,style.columnWidthPx));
      }
      for(let row=Math.max(r0,a);row<=Math.min(r1,c);row++) {
        if(style.rowHeight!=null)heights[row-r0]=Math.max(18,Math.min(180,style.rowHeight));
        for(let col=Math.max(c0,b);col<=Math.min(c1,d);col++) {
          const key=row+","+col;if(style.fill)fills.set(key,typeof style.fill==="string"?style.fill:style.fill.color);
          if(style.font)fonts.set(key,{...fonts.get(key),...style.font});
        }
      }
    }
    const width=widths.reduce((a,b)=>a+b,0)+1,height=heights.reduce((a,b)=>a+b,0)+1;
    if(width>20000||height>20000||width*height>50000000)throw new Error("Request a smaller Learning preview range");
    const scale=Number(options.scale)||1;if(scale<=0||scale>2)throw new Error("Invalid preview scale");
    const canvas=createCanvas(Math.ceil(width*scale),Math.ceil(height*scale)),ctx=canvas.getContext("2d");ctx.scale(scale,scale);ctx.fillStyle="#FFFFFF";ctx.fillRect(0,0,width,height);
    let y=0;
    for(let r=r0;r<=r1;r++) {let x=0;for(let c=c0;c<=c1;c++) {
      const w=widths[c-c0],h=heights[r-r0],key=r+","+c,font=fonts.get(key)||{};
      ctx.fillStyle=fills.get(key)||"#FFFFFF";ctx.fillRect(x,y,w,h);ctx.strokeStyle="#D8DEE5";ctx.strokeRect(x,y,w,h);
      ctx.save();ctx.beginPath();ctx.rect(x+3,y+2,w-6,h-4);ctx.clip();ctx.fillStyle=font.color||"#243746";ctx.font=`${font.bold?"bold ":""}${font.size||11}px Arial`;ctx.textBaseline="top";
      const text=String(sheet.rows[r]?.[c]??"");let line="",dy=y+5;
      for(const word of text.split(/(?<=\s)|(?=\n)/u)) { if(word.startsWith("\n")||ctx.measureText(line+word).width>w-10){ctx.fillText(line.trimEnd(),x+5,dy);dy+=(font.size||11)+4;line=word.replace(/^\n/,"");}else line+=word; }
      ctx.fillText(line.trimEnd(),x+5,dy);ctx.restore();x+=w;
    }y+=heights[r-r0];}
    const bytes=await canvas.encode("png");return {arrayBuffer:async()=>bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)};
  }
}
class LearningFileBlob { static async load(filename) { return {bytes:await fs.readFile(filename)}; } }
class LearningSpreadsheetFile {
  static async importXlsx(blob) {
    const source=Buffer.from(blob.bytes).toString("base64"),data=bridge("import",{source});const book=LearningWorkbook.create();book.source=source;
    for(const sheet of data.sheets){const s=book.worksheets.add(sheet.name);s.rows=sheet.rows;s.showGridLines=sheet.showGridLines;
      s.frozenRows=sheet.frozenRows;s.frozenColumns=sheet.frozenColumns;}
    return book;
  }
  static async exportXlsx(book) {
    const result=bridge("export",{model:{source:book.source,sheets:book.sheets}}),bytes=Buffer.from(result.content,"base64");
    return {save:async filename=>fs.writeFile(filename,bytes)};
  }
}
module.exports={LearningWorkbook,LearningFileBlob,LearningSpreadsheetFile,
  Workbook:LearningWorkbook,FileBlob:LearningFileBlob,SpreadsheetFile:LearningSpreadsheetFile};
