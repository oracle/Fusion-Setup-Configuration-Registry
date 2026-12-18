# SDT-UI browser qualification for release 26.10

Bind the approved test pod, project and task ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES. Use the visible setup page through a supported browser client or the desktop computer-use client in a standalone browser. Verify the host, signed-in account and task title. The implementer handles sign-in.

Run each case in the Fusion and third-party sections. Record one observation per section, field, operation and input variant under project artifacts. Capture the visible label, default, control state, input, trigger, exact message and code, locale and reopened value. Record unavailable actions and unexposed columns explicitly. A required marker alone cannot establish that a blank save fails.

| Case | Procedure |
| --- | --- |
| Read | Inspect the table, optional columns, Actions menu, create and edit forms. Inventory each field and each dependent control exposed by a controlling choice. Record values offered and whether inputs are selectable, derived or locked in each mode. |
| Create | Check that the stable synthetic name and code are unused. Starting with otherwise valid inputs, omit each field individually, clear its default and try whitespace. Exercise active and inactive creation, valid and unknown choices, duplicate name and duplicate code independently. For a text limit try one below, at and one above the limit. Record prevention at entry separately from a Save error. |
| Update | Inspect an existing row in each section. On a disposable row of verified ownership change each editable field individually, clear it, try an invalid value and test cancel. Check dependent values and sibling columns after reopening. Inspect seeded controls without changing existing seeded records. |
| Delete | Inspect action availability. On a run-owned saved row, cancel a deletion and verify presence, then confirm an approved deletion and verify absence. Exercise dependent-row rejection when an appropriate disposable dependency exists. Record removing an unsaved row separately. |

Use one dirty row at a time. Before a live mutation present the environment, operation, key and exact field values and obtain immediate approval. Reopen after each save and rejection to verify persistence. Stop writes on an unknown outcome until reconciled. Record any retained fixtures and incomplete variants.

Bind prevalidation rules to the observed section, operation and controlling values. Keep page evidence separate from loader qualification. Record an exact Fusion error only when the page displays it.
## Repeatable multibyte and lookup cases

| Case | Inputs and action | Read-back on 27A |
| --- | --- | --- |
| Description boundary | On a disposable Customer row, save 240 copies of 界, attempt 241, then test 239. Discard a rejected draft before reopening. | At 240 and 239, compare every character. At 241, verify the exact echoed length error and the previous 240 characters. Restore the initial Description and reopen. |
| Name boundary | Try 59, 60 and 61 copies of 界 in separate create attempts. Prefer an unused context code. | At 61, capture the field-specific length error. If another uniqueness check rejects a shorter Name, record persistence as unverified. |
| Name variants | With the same existing fixture name, try a lowercase variant and a space-padded variant. | Capture each conflicting field separately. A duplicate-code error alone cannot establish whether either Name would persist. |
| Unknown document code | Enter a synthetic absent code in an otherwise valid draft. Click Save and compare with the separate Tab lookup case. | Capture both lines of the invalid-value response. Discard, reopen and verify absence by name. |
