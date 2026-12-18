# Learning spreadsheet runtime

Simple Data Loader input workbooks use Learning's standard-library OOXML writer;
this path needs Python and preserves literal text, sheet order and visibility.

Rich business intake templates use the Learning-owned `learning_spreadsheet.cjs`
adapter and external `openpyxl` 3.1.5. Optional PNG previews also require external
`@napi-rs/canvas` 0.1.100. The adapter makes no Fusion calls and executes no cell
formulas. It preserves existing data validations, conditional formatting and
styles when editing a supported workbook. Macros, embedded objects, external
workbook links and cell formulas are rejected. Formula-looking input values are
stored as literal strings; validation and conditional-format expressions remain
Excel controls.

Install prerequisites in a separate runtime outside the repository. Use
`learning-management-common/requirements.txt` for Python and the exact dependency
in `learning-management-common/package.json` for Node. Keep all dependencies and
package-manager output outside the checkout. Existing environment setup and
installation approval rules still apply.

For direct Node invocations, set `LEARNING_SPREADSHEET_PYTHON` to the Python
executable with openpyxl installed (Windows: the actual `python.exe` path), and
`NODE_PATH` to the external `node_modules` directory containing canvas and its
platform binding. If the Python override is absent, the adapter uses the active
`VIRTUAL_ENV` interpreter, then `python3` on PATH. Python workflow wrappers select
their current interpreter. Existing `DATA_LOADER_ARTIFACT_NODE` and
`DATA_LOADER_ARTIFACT_NODE_MODULES` options select Node and its modules in wrappers
that already expose those settings. No package is downloaded automatically.

Previews display template values and recorded formatting. They do not calculate
formulas or reproduce Excel's complete layout engine. Review the generated XLSX
in the existing workflow before a load proposal; generating a workbook or preview
does not authorize a Fusion operation.
