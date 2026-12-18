# Desktop Excel handoff

The customer operates Excel using the selected workbook's supported controls and
their organization's workbook trust process. FSCR prepares and verifies the
artifacts and records review and deployment approval.

- [Manual JSON import and independently verified workbook](steps/json-to-workbook.md)
- [Workbook acceptance](steps/workbook-review.md)
- [Excel rule ZIP generation and verification](steps/workbook-to-zip.md)

Prepared rules default to UTF-16LE with BOM for SRC file import. An FYI hierarchy
handoff can contain a separate import file and precise routing cell updates. The
prepared candidate remains the rule and verification authority.

The former desktop adapters and commands for automated import, export and ZIP
recovery are retired. Reverification, reconciliation and qualification commands
can read existing native run evidence. For a new run, use the manual procedure.
