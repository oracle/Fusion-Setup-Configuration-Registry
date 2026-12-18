# Data Loader handoff and final verification

Use core.data-loader with the active Run Book task GL_MANAGE_DAILY_RATES and FBDI input ZIP. Discover the deployed BO using the native CSV filename and the loader’s advertised filename action or its documented paginated metadata fallback. Require the matching Manage Daily Rates object, GlDailyRatesInterface prefix, fin/generalLedger/import account and a valid adapter ID from that same record. Preserve the selected target and adapter for approval. A missing, conflicting or ambiguous registration must be resolved before submission. Never hard-code a pod’s adapter ID.

At handoff, compare the digest of the ZIP captured by Core with the package receipt and confirm the selected environment and task. Stop on a mismatch or failed Core validation. If the target baseline or control evidence has changed since preparation, rebuild the eligible subset and obtain a fresh preview and approval. After authoritative preview and approval, submit once using the existing loader. Track Load Interface File for Import and its Import and Calculate Daily Rates child. Native orchestration submits the child; avoid a second submission. Fetch core diagnostics, logs, bad files and per-job results, including warnings and partial outcomes. Staging summaries and post-cleanup zero counts cannot prove success or absence of rejections. GL cleans successful and failed interface records by request. Re-read exact dates in both directions against the stored before/expected state; verify approved attributes through the applicable target evidence. For updates with unknown source, compare each direction even when ESS succeeds. Report a protected or unchanged direction when the requested change was skipped. Record unverified attribute outcomes where read-back omits DFFs. Separate newly changed, unchanged-before-submission, failed and unconfirmed days. An ambiguous timeout requires reconciliation before any corrected preview or retry.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GLDR.HANDOFF | terminal | 70 | terminal | none | GLDR.DESIGN | stop | Return validated package to Core for preview and approval |
| GLDR.STOP | terminal | 90 | terminal | none | none | stop | Report shared blocker or zero eligible rows; no load |
