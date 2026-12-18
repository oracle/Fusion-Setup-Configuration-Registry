import { readWorkbookRanges } from "../../scripts/workbook_runtime.mjs";

const escapeHtml = value => String(value ?? "").replace(/[&<>"']/g, character => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[character]);

function bounds(address) {
  const parts = /^([A-Z]{1,3})([1-9]\d{0,6})(?::([A-Z]{1,3})([1-9]\d{0,6}))?$/i.exec(address);
  if (!parts) throw new Error("Preview range must be an Excel cell or range such as A1:H8.");
  const column = label => [...label.toUpperCase()].reduce((n, letter) => n * 26 + letter.charCodeAt(0) - 64, 0);
  const left = column(parts[1]), top = Number(parts[2]);
  const right = column(parts[3] ?? parts[1]), bottom = Number(parts[4] ?? parts[2]);
  if (left > right || top > bottom || right > 16384 || bottom > 1048576)
    throw new Error("Preview range is outside the worksheet.");
  return {left, top, right, bottom};
}

function intersect(a, b) {
  const area = {left: Math.max(a.left, b.left), top: Math.max(a.top, b.top),
                right: Math.min(a.right, b.right), bottom: Math.min(a.bottom, b.bottom)};
  return area.left <= area.right && area.top <= area.bottom ? area : null;
}

function renderSheet(name, address, area, ranges, merges, header) {
  const covered = new Map();
  for (const merge of merges) {
    const visible = intersect(area, merge);
    if (!visible) continue;
    for (let row = visible.top; row <= visible.bottom; row++) {
      for (let col = visible.left; col <= visible.right; col++) {
        covered.set(`${row},${col}`, row === visible.top && col === visible.left
          ? {visible, source: merge} : null);
      }
    }
  }
  const rows = [];
  for (let row = area.top; row <= area.bottom; row++) {
    const cells = [];
    for (let col = area.left; col <= area.right; col++) {
      const merge = covered.get(`${row},${col}`);
      if (merge === null) continue;
      const source = merge?.source ?? {top: row, left: col};
      const value = source.anchor ? ranges[source.anchor].values[0][0]
        : ranges[address].values[row - area.top][col - area.left];
      const tag = row === header ? "th" : "td";
      const attrs = merge ? ` rowspan="${merge.visible.bottom - merge.visible.top + 1}" colspan="${merge.visible.right - merge.visible.left + 1}"` : "";
      const text = typeof value === "string" && /^\d{4}-\d{2}-\d{2}T00:00:00$/.test(value)
        ? value.slice(0, 10) : value;
      cells.push(`<${tag}${attrs}>${escapeHtml(text)}</${tag}>`);
    }
    rows.push(`<tr>${cells.join("")}</tr>`);
  }
  return `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>${escapeHtml(name)} — workbook preview</title>
<style>
body{font:16px system-ui,sans-serif;margin:2rem;color:#173d2a}
table{border-collapse:collapse}td,th{border:1px solid #b5c9be;padding:.45rem .7rem;
text-align:left;vertical-align:top;min-width:5rem;max-width:28rem;white-space:pre-wrap;overflow-wrap:anywhere}
th{background:#dcebdc}tr:nth-child(even){background:#f5f8f6}
</style>
<h1>${escapeHtml(name)}</h1>
<p>Read-only preview · ${escapeHtml(address)}. Edit the XLSX workbook to make changes.</p>
<table aria-label="Workbook preview"><tbody>${rows.join("\n")}</tbody></table>
</html>\n`;
}

export function renderHtmlPreviews(bytes, workbook, requestedRange, command) {
  const address = requestedRange.toUpperCase();
  const area = bounds(address);
  if (area.right - area.left >= 30 || area.bottom - area.top >= 50) {
    throw new Error("Preview range must fit within 30 columns and 50 rows.");
  }
  const sheets = [...workbook.sheets.keys()];
  const merges = new Map(sheets.map(name => [name, []]));
  for (const [name, operation, range] of workbook.operations) {
    if (operation !== "merge") continue;
    const merge = bounds(range);
    if (intersect(area, merge)) merges.get(name).push({...merge, anchor: range.split(":")[0]});
  }
  const ranges = Object.fromEntries(sheets.map(name => [name,
    [...new Set([address, ...merges.get(name).map(merge => merge.anchor)])]]));
  const values = readWorkbookRanges(bytes, ranges);
  return sheets.map(name => renderSheet(name, address, area, values[name],
    merges.get(name), command === "create" ? 4 : name === "Package" ? 3 : 1));
}
