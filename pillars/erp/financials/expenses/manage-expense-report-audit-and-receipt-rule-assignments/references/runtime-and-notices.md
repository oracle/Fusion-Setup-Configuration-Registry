# XLSX runtime and notices

CSV intake, native package validation and workbook generation use Python's
standard library. XLSX intake uses the exact external dependencies in the
task's requirements.txt: openpyxl 3.1.5 and et-xmlfile 2.0.0. Use an isolated
environment derived from the approved workspace Python, outside the checkout.
The reader checks these versions and rejects the optional lxml parser before
importing openpyxl. Do not install or vendor dependency implementations into
this skill or the project workspace, or silently change a customer's runtime.
Use the approved dependency provisioning workflow when the reviewed runtime is
unavailable; a runtime error is not invalid customer data.

The multi-BU readers also check this same runtime before using openpyxl's
read-only formula translator to expand native Excel shared-formula storage.
They accept only bounded well-formed shared groups and legal calculation flags,
then compares every expanded formula with the regenerated owned graph.
It never evaluates customer formulas or uses their caches as business values;
array/data-table formulas and unknown formula attributes remain rejected.

The minimal runtime has no optional parser, test, documentation or build extras.
openpyxl requires et-xmlfile; et-xmlfile declares no runtime dependencies.
No dependency source, wheel, binary or copied implementation is distributed
with this skill. Runtime artifacts and installation evidence stay outside Git.

The exact maintainer-published release artifacts were retrieved from PyPI and
their SHA-256 values checked against release details. Their license bytes were
also compared with installed distribution notices. Reviewer evidence and
artifact identities remain in the active project; notices are retained here.

| External dependency | License and retained notice |
|---|---|
| openpyxl 3.1.5 | MIT; notices/openpyxl-et-xmlfile-MIT.txt |
| et-xmlfile 2.0.0 | MIT plus the Python-derived portions described in notices/et-xmlfile-Python-license.txt; retain both notices |

These licenses permit commercial use and distribution subject to their notice
and other stated conditions. FSCR includes references and original integration
code, with no modifications to either dependency. Retain the full notices if
distributing this skill; recipients obtain their own reviewed dependencies.
The Python notice includes the historical Python license chain and its
no-endorsement conditions. No permission to use third-party trademarks is
implied. A different version or optional dependency graph needs a new review.
