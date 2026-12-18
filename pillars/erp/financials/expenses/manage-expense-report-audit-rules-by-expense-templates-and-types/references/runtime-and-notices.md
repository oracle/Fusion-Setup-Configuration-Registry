# Runtime and notices

Local mapping, reference checks and FSM preparation use Python standard-library
modules and original FSCR domain helpers. They perform no network operations.
The declared sibling assignment skill supplies its public native package and
project path contracts. No source code or wheel from an external dependency is
bundled here.

XLSX intake requires the isolated graph pinned in scripts/requirements.txt:
[openpyxl 3.1.5](https://pypi.org/project/openpyxl/3.1.5/) and
[et-xmlfile 2.0.0](https://pypi.org/project/et-xmlfile/2.0.0/).
Use a reviewed Python 3.12 environment without optional lxml. Runtime checks
reject a different parser graph before opening workbook content. Archive
preflight rejects entity declarations, unsafe paths, oversized content, macros,
external connections and embedded objects. The reader never evaluates formulas.

The versions use MIT licensing; et-xmlfile also includes Python-derived code
under its Python license. Commercial use and sharing are permitted subject to
their notices. Complete notices are retained in the declared sibling package:

- [MIT notice](../../manage-expense-report-audit-and-receipt-rule-assignments/references/notices/openpyxl-et-xmlfile-MIT.txt)
- [et-xmlfile Python notice](../../manage-expense-report-audit-and-receipt-rule-assignments/references/notices/et-xmlfile-Python-license.txt)

Retain those notices when distributing FSCR with these dependencies. Reviewed
exact-version license and runtime provenance belongs in project audit evidence;
do not put environments, installed libraries or customer workbooks in commits.
The blank workbook asset is original FSCR input-table design, authored with the
bundled spreadsheet tooling; generation populates it using standard XML/ZIP
modules and requires no spreadsheet authoring package at runtime.
