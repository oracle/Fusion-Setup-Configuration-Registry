# Validate the full design

Present the normalized changes and report no-ops before building a candidate. Require an immutable candidate and its applicable Run Book or Data Loader approval. Qualify header description updates with a fresh exact-task export, including translation effects. Use Name to identify the existing header and preserve its Fusion identifier. Only the header Description can be updated. Reject requests to override this boundary, including direct detail and translation writes. End-dating, condition edits and physical deletion are unsupported. Child cascade and recovery after deletion have not been verified. For a create involving a trigger condition, stop at the package boundary. For any design containing a create, finish local candidate validation and stop before Run Book import preview. Live update and rollback require an existing header. Never report a header-only import as proof of a working contract trigger. Bind the agreed US translation effect to the same update operation and its exact before and after values. Include the effect in the preview and verify both descriptions after import. Keep the ZIP header-only for this change.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IPOB.DESIGN | decision | 40 | design_enforcement | ready->IPOB.END;blocked->RETURN_ISSUES | IPOB.READY | stop | Before handoff |
