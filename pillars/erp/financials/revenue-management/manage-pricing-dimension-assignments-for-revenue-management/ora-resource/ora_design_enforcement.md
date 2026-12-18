# Pricing dimension assignments - Design enforcement

## Design Rules

| Condition | Required Action |
| --- | --- |
| Input references bands, structures or SSP profiles | Route those changes to their owning task |
| Unqualified write, create, key change, deletion or clearing | Hold the request and identify the missing field-level evidence |
| Partial update | Preserve sibling details, translations and unrelated assignments. Omission semantics must be established before any partial-package handoff |

Reconciliation always checks the exact detail and translation keys under every affected header and the unchanged fields on its existing children. The option to skip unrelated baseline rows applies only outside this child check.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PDA.DESIGN | decision | 40 | design_enforcement | ready->PDA.HANDOFF;blocked->RETURN_ISSUES | PDA.READINESS | stop | Before candidate handoff |

## English Description update

VRM_PRICE_SEG_ASSIGN_HDRS_VL selects the translation Description for USERENV('LANG'). For a verified US-language assignment, pair the header Description edit with the same Description on its existing US row. Require the parent name, original Description and US source language to match. Preserve the translated name, both language codes and every other language row. Verify both Description values in a fresh export after import. The live qualification was on 27A. Preserve the legacy header-only behavior for a 26.10 assignment without a US row. Other releases require a matching existing US row before building a Description update.

Release evidence comes from VRM_PRICE_SEG_ASSIGN_HDRS_VL.view lines 207 and 252–254, PriceSegmentAssignHeadersTranslationEO.xml lines 49–80, and PriceSegmentAssignmentServiceAMImpl.java lines 435–451.
