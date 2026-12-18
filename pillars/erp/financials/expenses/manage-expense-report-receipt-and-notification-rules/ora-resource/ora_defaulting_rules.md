# Receipt rule defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RECEIPT.DEFAULT | step | 40 | apply_default | pass->RECEIPT.DESIGN;fail->RECEIPT.ISSUES | RECEIPT.DEPENDENCY | stop | Receipt rule task validation |

The FSM CSV transform enables explicit XML nulls for participating view objects (SRC-FSCORE-CSV-NULLS). A blank value in a selected CSV column can reach the import as an explicit null. Preserve explicit user values. On create, require explicit values for applicable policy settings or evidence that a blank gives the intended behavior. UI defaults and entity declarations do not establish what FSM persists from a blank cell.

## Copy an existing receipt policy

When the user explicitly chooses a rule to copy, use its one exact row from a current export of the destination task, environment, and release. Use the requested new name and Description. Copy the source-backed, populated policy values explicitly, verify supplied lookup codes in the destination, and preserve the donor's observed blank policy cells without requesting defaults. Stop if any populated policy field lacks a qualified create contract or if a policy setting conflicts with the request. Exclude generated audit values and business-unit assignment rows. Compare every business field in the exact candidate against the authorized donor and requested changes.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EXM_RCPT_MANAGEMENT_RULE.CcPaymentHoldCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.EmpPaymentHoldCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.HoldCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.HoldReportCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.ImgReceiptDueCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.NotifFilerOverdueFlag | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.RcptReceivedNotifCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.ReceiptRequiredCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |
| EXM_RCPT_MANAGEMENT_RULE.DefaultRcptCheckinDateCode | No automatic value | On update preserve the baseline payload value unless explicitly changed. On create confirm an explicit value when applicable. Stop if valid handling of an omitted or blank cell is needed and lacks evidence. | No |  |

Evidence: SRC-RECEIPT-PRIMARY-EO, SRC-RECEIPT-PRIMARY-VO, SRC-RECEIPT-UI-VO and SRC-FSCORE-CSV-NULLS. Supply an explicit applicable value on create. A blank CSV cell does not request a default.
