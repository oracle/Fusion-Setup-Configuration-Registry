# Check import eligibility

Compare the exact requested operation with the baseline using the verified portable keys. Preserve every unrelated detail and language row. Include creation requirements and defaults in a create preview only after qualification for the requested band type. An unresolved field or unsupported change blocks that operation.

## Design Rules

| Rule | Required Lookup |
|---|---|
| Match the baseline row before updating it | pricing_band_identity |

## Design Lookup Requirements

| Resolver | When Required | Values Needed |
|---|---|---|
| pricing_band_identity | Before an update | Unique baseline row and parent association |

## Task nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANDS.DESIGN | decision | 20 | design_enforcement | ready->BANDS.END;blocked->RETURN_ISSUES | BANDS.INPUT | stop | Before handoff |

### Header description reconciliation
The description is backed by a language-specific translation entity keyed by header ID and Language. Compare every existing language row after a header-only description update. An existing US row with SourceLang US may mirror the header change only if its old description matched the original header, its new description equals the requested and persisted header description, and the import omitted that translation row. Record the observed change in the reconciliation report. Continue checking every other translation field, detail and existing header. An unchanged US description also satisfies preservation.

Evidence: design workbook, Translation Persistence, and verified FSM import request 276119. Independent translation writes remain unqualified.

### Manual UI edit and delete eligibility

For an existing modified or unmodified detail, the editability override delegates EndDate and designated flexfields to superclass handling. For other fields, an assigned detail blocks editing. When SegmentValue is populated, the method requires a non-null active-value rowset with a next row and searches it by SegmentValueId. An unusable rowset or a missing ID blocks the edit. A null SegmentValue skips this lookup and proceeds to the remaining edit guards. Subject to those checks, amount and quantity edits are limited to the bounds and set-band edits to SegmentValue. Seed mode delegates to the superclass.

The UI has separate handlers for changing currency, duplicating a band, deleting selected lines, saving, saving and closing, and cancelling. Change Currency reads ChangeCurrCode from each selected line's parent. It assigns the parent value if the line currency is null or differs, and skips an equal populated currency. The handler catches and logs a lookup exception, then continues into row access. A failed lookup therefore does not guarantee that the line is safely skipped (Imperative Rule Candidates!C13:H13).

The delete eligibility method blocks deletion when the header has an FMV template pricing assignment, a selected line cannot be resolved, or a selected line has AssignedToPrcCombFlag Y. Consult the selected operation's guard and record state when interpreting UI behavior. These UI operations supply no qualified FSM duplicate, delete or cascade contract.

Evidence: **Imperative Rule Candidates!C2:H2, C13:H19 and C52:H72**, **Taskflow Modes and Guards** and **Mode Interpretation Policy**.

### Recovery for governed field updates

For rollback of an evidence-unresolved update, obtain fresh implementor approval and supply its JSON file with `rollback --inverse-approval`. Bind `currentExportSha256` to the independent export ZIP and `forwardDesignSha256` to the canonical forward blueprint digest. Include the exact generated inverse `operations` (RB-OP-001, etc., with original values, the portable target key and both preservation flags true) and fresh `evidenceUnresolvedUpdateOverrides` bound to those inverse operation IDs and fields. Review the rollback ZIP before submission. Drift or missing approval stops the build. A change to the parent SegmentType requires separate qualification.
