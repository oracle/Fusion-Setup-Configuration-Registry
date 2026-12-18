import {spawnSync} from 'node:child_process';
import {accessSync, constants, lstatSync, readlinkSync, realpathSync, statSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import fs from 'node:fs/promises';
import path from 'node:path';

const script = fileURLToPath(new URL('./workbook_runtime.py', import.meta.url));

function checkTrustedPath(filename, checked = new Set()) {
  if (process.platform === 'win32') return;
  const uid = process.getuid();
  for (let entry = filename; ; entry = path.dirname(entry)) {
    if (checked.has(entry)) return;
    checked.add(entry);
    const stat = lstatSync(entry);
    const stickySystemDirectory = stat.isDirectory() && stat.uid === 0 && (stat.mode & 0o1000) !== 0;
    if ((stat.uid !== uid && stat.uid !== 0) ||
        (!stat.isSymbolicLink() && (stat.mode & 0o022) !== 0 && !stickySystemDirectory)) {
      throw new Error('The workbook Python executable must be in a trusted environment.');
    }
    if (stat.isSymbolicLink()) {
      checkTrustedPath(path.resolve(path.dirname(entry), readlinkSync(entry)), checked);
    }
    if (entry === path.dirname(entry)) return;
  }
}

export function workbookPython() {
  const python = process.env.FSCR_WORKBOOK_PYTHON;
  if (!python || !path.isAbsolute(python) || python !== path.normalize(python)) {
    throw new Error('Set FSCR_WORKBOOK_PYTHON to the absolute executable path of the workbook environment.');
  }
  try {
    checkTrustedPath(python);
    const resolved = realpathSync(python);
    if (!statSync(resolved).isFile()) throw new Error('Workbook Python must be a regular executable.');
    checkTrustedPath(resolved);
    accessSync(resolved, constants.X_OK);
  } catch (error) {
    throw new Error('Cannot verify the configured workbook Python executable.', {cause: error});
  }
  // Launch through the validated environment path so Python discovers its venv.
  return python;
}

function invoke(operation, payload) {
  const result = spawnSync(workbookPython(), ['-I', script, operation], {
    input: JSON.stringify(payload), encoding: 'utf8', timeout: 60000, maxBuffer: 64 * 1024 * 1024,
  });
  if (result.error || result.status !== 0) {
    throw new Error(String(result.stderr ?? '').trim() || 'Workbook runtime failed. Check the configured Python and workbook dependencies.');
  }
  return JSON.parse(result.stdout);
}

function columnName(number) {
  let name = '';
  while (number > 0) {
    number--;
    name = String.fromCharCode(65 + number % 26) + name;
    number = Math.floor(number / 26);
  }
  return name;
}

class Sheet {
  constructor(workbook, name) {
    this.name = name;
    this.add = (kind, ...args) => workbook.operations.push([name, kind, ...args]);
    this.freezePanes = {
      freezeRows: count => this.add('freeze', 'row', count),
      freezeColumns: count => this.add('freeze', 'column', count),
    };
    this.tables = {
      add: (address, header, tableName) => ({
        set style(value) { workbook.operations.push([name, 'table', address, header, tableName, value]); },
      }),
    };
  }

  set showGridLines(value) { this.add('grid', value); }
  set tabColor(value) { this.add('tab', value); }
  mergeCells(address) { this.add('merge', address); }
  addNote(address, body) { this.add('note', address, body); }

  getRange(address) {
    const add = (kind, value) => this.add(kind, address, value);
    const format = new Proxy({}, {set: (_target, field, value) => {
      add('format', {[field]: value});
      return true;
    }});
    return {
      get format() { return format; },
      set format(value) { add('format', value); },
      set values(value) { add('values', value); },
      set dataValidation(value) { add('validation', value); },
      merge() { add('merge'); },
      setNumberFormat(value) { add('number', value); },
    };
  }

  getRangeByIndexes(row, column, height, width) {
    return this.getRange(`${columnName(column + 1)}${row + 1}:${columnName(column + width)}${row + height}`);
  }
}

export class Workbook {
  static create() { return new Workbook(); }

  constructor() {
    this.operations = [];
    this.sheets = new Map();
    this.worksheets = {
      add: name => {
        if (this.sheets.has(name)) throw new Error('Duplicate workbook sheet.');
        const sheet = new Sheet(this, name);
        this.sheets.set(name, sheet);
        this.operations.push([name, 'sheet']);
        return sheet;
      },
      getItem: name => {
        const sheet = this.sheets.get(name);
        if (!sheet) throw new Error('Workbook sheet is missing.');
        return sheet;
      },
    };
  }

  recalculate() {
    // Authored workbooks contain literal inputs and list validation, no formulas.
  }

  build() {
    if (this.built?.length !== this.operations.length) {
      this.built = {length: this.operations.length, ...invoke('build', this.operations)};
    }
    return this.built;
  }

  async inspect({searchTerm, options = {}}) {
    const match = new RegExp(searchTerm);
    const limit = options.maxResults ?? 20;
    const hits = this.build().errors.filter(hit => match.test(hit.value)).slice(0, limit);
    return {ndjson: hits.map(hit => JSON.stringify(hit)).join('\n')};
  }

  async render(request) {
    const [image] = this.renderPreviews([request]);
    return image;
  }

  renderPreviews(requests) {
    const images = invoke('previews', {workbook: this.build().workbook, requests});
    return images.map(png => new Blob([Buffer.from(png, 'base64')], {type: 'image/png'}));
  }
}

export class SpreadsheetFile {
  static async exportXlsx(workbook) {
    const built = workbook.build();
    const data = Buffer.from(built.workbook, 'base64');
    const metadata = built.sheets.map(sheet => JSON.stringify(sheet)).join('\n') + '\n';
    return {
      data,
      sidecars: [{pathSuffix: '.inspect.ndjson', data: Buffer.from(metadata, 'utf8')}],
      save: filename => fs.writeFile(filename, data),
    };
  }
}

export function readWorkbookRanges(bytes, ranges) {
  return invoke('read', {workbook: Buffer.from(bytes).toString('base64'), ranges});
}

export function readWorkbookSheets(bytes) {
  return invoke('sheets', {workbook: Buffer.from(bytes).toString('base64')});
}
