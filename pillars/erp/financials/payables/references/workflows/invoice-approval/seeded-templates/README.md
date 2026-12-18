# Bundled Invoice Approval template

`Invoice Approval Basic Template.xlsm` is the supplied Oracle SRC source
workbook for `FinApInvoiceApproval`, template version `11.13.25.10.0`.
Its SHA-256 is
`dac9a7908871515a2cf0324a8c50b9b5bd517d9da0118a9b9d1fb9cbd8b7400a`.
The bundled derivative removes print-header/footer classification text on six
sheets and one unresolved printer-settings part. Vendor VBA and worksheet
print layout settings are preserved.
This content cleanup does not establish publication clearance; distribution
remains subject to the repository publication review.

The source includes illustrative starter rules and a test-account approver.
These examples are not policy defaults or a reviewed deployment. Import the
complete desired JSON, independently verify the populated workbook, and obtain
the consumer's confirmation through the shared SRC workflow before deployment.
Imported workbooks, customer policies and generated deployment packages belong
in the selected untracked project workspace, not this directory.

The profile's `basicTemplate` identifies the assisted copy source. Manual users
can choose any listed workflow template and receive a fresh working copy. The
list is maintained as current; no version negotiation is required. Selection
reads workbook metadata and pins source identity/digest for integrity. Do not
silently replace this file with an imported or saved customer workbook.

To include the supplied-template checks in the local test suite, set
`FSCR_SRC_TEST_TEMPLATE` to this workbook's absolute path when running
`python3 -B -m unittest discover -s pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/tests`.
These tests inspect files and use synthetic fixtures; they do not run Excel
macros or contact Fusion.
