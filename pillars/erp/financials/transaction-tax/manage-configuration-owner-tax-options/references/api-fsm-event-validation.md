# WHT event validation without UI

Use SRC-COTO-API-FSM-POLICY, SRC-COTO-EVENT-REST, SRC-COTO-WHT-HELP-26D and current same-target FSM evidence. This is a composite reference check, not a new Fusion API or proof that the importer enforces every UI predicate.

## Confirmed REST request

Route through core.fusion-api.rest-api-client with the selected environment, standard Fusion OAuth scope, REST-Framework-Version 9 and onlyData=true:

```text
GET /fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV
finder=PrimaryKey;ApplicationId=200,EventClassCode=PREPAYMENT INVOICES
limit=100
```

Use the advertised finder; two q-expression variants were rejected with HTTP 400 in target testing. Parser failures are unavailable query evidence, not invalid business data. The tested finder returned HTTP 200, one complete item, ApplicationId 200, EventClassCode PREPAYMENT INVOICES, EventClassName Prepayment Invoices, and advertised key 200,AP_INVOICES,PREPAYMENT%20INVOICES. Do not generate a resource hash or use UI ordinal option values as import codes.

## Required combined proof

1. Bind the read to the exact HTTPS target and application/entity/event/mode request. Require HTTP 200, offset 0, count 1, one item and hasMore=false. A generic application-wide result, truncated page, zero or ambiguous match does not pass.
2. Verify the documented WHT domain: Payables (200), AP_INVOICES, STANDARD INVOICES or PREPAYMENT INVOICES, mode W. The public WHT task guide explicitly describes these processing options. This documented domain closes the tax-mode gap in the SLA API; it does not establish a blanket domain for indirect-tax COTO.
3. Validate a fresh successful genuine ZX_MANAGE_CONFIGURATION_OWNER_TAX_OPTIONS export with the task adapter. Require same target and current tuple/mode corroboration. Historical AR WHT rows do not expand the documented WHT create domain. Never infer event eligibility solely from a migrated record.
4. Use scripts/validate_event_reference.py against a captured evidence envelope containing environmentOrigin, endpoint, sourceKind REST, finder, httpStatus, capturedAt, baselineSha256, exact context and response. The helper writes JSON only to stdout and performs no network or file writes. It rejects evidence older than 30 minutes, future timestamps, changed baseline/target/context, UI receipts and incomplete/ambiguous results. The envelope is provenance recorded by the host, not a cryptographically authenticated receipt. Refresh it if any bound input changes; do not relabel old evidence as fresh.
5. Independently verify exact BU/PTP identity, the requested period and regime set. Preserve the distinction between REST accounting identity, documented WHT eligibility, configured FSM corroboration, and final native import acceptance. If any required component is unavailable, retain the gap; never fall back to a page or speculative BOSS endpoint.

The helper intentionally covers the documented AP WHT tuples only. Other modes/events need their own source-backed API/FSM reference contract. Browser sign-in is allowed only for authentication; no current page LOV/search/validation screenshot is permitted.

## WHT controls and execution

Resolve WHT-specific controls explicitly. Apply Withholding maps to ProcessForApplicabilityFlag; Process Transaction Taxes to TrxTaxWhtApplicabilityFlag; Allow Manual Withholding to AllowManualLinesFlag. Calculation point uses I/P/B. Tax Invoice Creation Point uses blank/INVOICE/PAYMENT/BOTH. WHTSTCC excludes Both calculation point. Accounting determination date uses GL_DATE; retain source-backed label/code mappings and verify actual saved values. Do not transfer indirect-tax controls as defaults or silently apply UI defaults.

Prepare one immutable native package with all required controls, core Data Loader approval, a single submission, native diagnostics, then fresh FSM reconciliation of every requested field and all unspecified rows. A successful reference check never authorizes a data load.
