# Mapping inputs

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Reversal Reason | Existing reason code or displayed meaning | Ask for a reason | Offer enabled choices for the target language | Every row | resolve_reversal_choices |
| Reversal Category | Existing category code or displayed meaning | Ask for a category | Offer enabled category choices from the target | Every row | resolve_reversal_choices |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required selections | Reject missing, blank or ambiguous choices, including on disabled rows. Validate code lengths of at most 30 against the resolved values, not the displayed meanings | Every row | resolve_reversal_choices |
| Enabled | Accept Yes/No, true/false or Y/N and serialize Y/N. Reject ambiguous text and explicit null | When supplied | |
| Payment Standard | Allow omitted or empty free text, or an identifier up to the target VARCHAR2(150) capacity. Preserve supplied case and punctuation. Block overlength values without truncation and check target length semantics for multibyte text near the limit | Every row | |
| Scope | Accept one row or a nonempty batch. Identify all invalid rows. Reject update/delete intent, physical IDs, audit values or a request to invent a lookup code | At intake | |

## Observed form behavior

A new row opened with both selections blank, Enabled checked and Payment Standard empty. Saving a blank row flagged both selectors. The target offered five category meanings: Credit card chargeback reversal, Credit card refund reversal, Nonsufficient funds, Reverse payment and Stop payment. Present the current target list at runtime.

Five distinct reasons saved across the five categories and survived reopening the task. Both checkbox states worked with a blank or populated payment standard. When operating the form, enter the category and standard before clearing Enabled: disabled rows display those fields as read-only and retain existing values. FSM serializes their final values together. Attempting a second row for a disabled reason with a different category raised AR-857108.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.INPUT | decision | 20 | validate_input | valid->RMAP.LOV;invalid->RMAP.ERROR | RMAP.DEFAULT | stop | Check supplied business fields after eligible defaults. Reference resolution, duplicate receipts and candidate bytes are evaluated at their owning stages |
