# Reviewed workbook-to-proposal mapping

Use `cap_input_reader.extract(path)` followed by
`cap_document_mapping.map_sheet(extracted, sheet=<selected sheet>, header_row=1)`
in the local intake workflow. Keep extracted content ephemeral/private. This does
not contact Fusion, execute Office content or prepare a load.

For UTF-8 CSV use `cap_document_mapping.map_csv(extracted)` instead. A
[business-input template](../assets/cap-business-intake.csv) is supplied directly;
replace the synthetic row. It is not a Fusion DAT or contributor attachment.
CSV uses the same case-sensitive business headers, preserves text IDs, quoted
commas and multiline descriptions, and retains physical start/end line numbers
for every logical record. Select logical record numbers for create drafting.
Malformed quoting, unequal column counts, duplicate headings and more than100
data records/64columns are refused. These are local intake bounds, not Fusion
business limits. Blank optional values do not request deletion or clearing.

The explicitly selected worksheet may contain these business headers:
Content group, CAP name, Description, Who can view, Who manages,
Central administrators. Content group is required. Other sheets are not used;
do not assume sheet name or company ownership from the workbook filename.

The result retains row/cell provenance and the source hash. Formula/hidden/numeric
business cells and missing groups require review. Unknown columns are reported;
duplicate mapped headers or coordinates fail. No unresolved rows are silently
converted into a complete proposal. Hidden columns, rows and sheets are flagged.
Merged cells are explicitly flagged and cannot enter a create draft until their
grouping is clarified in a revised literal input. No fill-down or cached-formula
calculation is performed. No spreadsheet display-format interpretation.
Question rows retain supplied literal values and review-cell text in the private
in-memory result; never copy those details into public or project records.

Only after the requester has identified create intent for explicit row numbers,
call `draft_creates(mapping, confirmed_rows=[...])`. This creates a local proposal,
not write approval. It refuses unresolved rows/unknown columns; mixed create/update
workbooks need explicit interpretation rather than an automatic create default.
The helper preserves supplied text, labels generated defaults as proposals, and
retains `approval=null` and `write_eligible=false`.

Contributor roster columns are not resolved or uploaded by this business mapper.
Use [workbook contributor intake](contributor-workbook-intake.md) for explicit
sheet/profile mapping and complete row accounting, with real data kept
outside project records. Role wording never grants access. Blank optional create
cells use disclosed proposal defaults, not evidence of server defaults; omitted
update fields must remain unchanged in the dedicated update workflow.

Supported extraction tests use synthetic OOXML containers. A representative user
workbook, visual interpretation and fresh conversational acceptance are separate
verification stages; do not claim them from local fixtures. Images/OCR remain
unavailable until a supported provider is selected. An installed PDF text reader
does not establish image OCR support.
