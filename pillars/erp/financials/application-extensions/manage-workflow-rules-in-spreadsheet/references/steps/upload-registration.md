# Register the approved rule ZIP

Follow the [SRC deployment contract](../src-upload-contract.md). The approved
`deploy` command calls ERP Data Insights with phase `prepare-upload`, the
registered workflow code, the approved ZIP filename and its byte size.

Advance only on HTTP 200 with positive workflow/upload IDs, an opaque Document
ID, and signed WCC upload metadata. Match the returned workflow to the approved
ID. Retain every validated ID returned on an error and reconcile the saved run.
Signed transfer parameters stay in memory for the [WCC transfer](attachment-upload.md).
