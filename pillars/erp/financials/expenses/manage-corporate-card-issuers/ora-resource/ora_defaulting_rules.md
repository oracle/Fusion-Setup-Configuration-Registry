# Corporate card issuer defaulting evidence

The following observations describe server behavior. The candidate preserves all exact CSV columns and blank cells; no new user identifiers are silently generated. Proposed defaults must be disclosed in the design preview. Missing XML elements and present blank values are not equivalent.

## Observed Server Defaults

| Field | Observed behavior | Boundary | Evidence |
|---|---|---|---|
| CreatedByModule | Blank root falls back to AP_SUPPLIERS_API | Downstream module validation unresolved | SRC-CS-IMPORT |
| CreatedByModule1/2/3 | Blank child falls back to root then AP_SUPPLIERS_API | Per-entity assignments only; no global workbook default | SRC-CS-IMPORT |
| PartyType | OrganizationPartyVO defaults ORGANIZATION | Exported PartyType is not assigned by issuer hook | SRC-CS-ORGVO |
| PartyUsageCode | New party usage explicitly CREDIT_CARD_PROVIDER | Not a general editable enumeration | SRC-CS-IMPORT |
| PartySiteName | Blank becomes EXM_PARTY_SITE_ plus PartyName | Only missing-site branch; do not overwrite existing names | SRC-CS-IMPORT |
| Status | PartyEO declares A but hook explicitly assigns input Status | Do not assume blank input preserves default A | SRC-CS-EO; SRC-CS-IMPORT |
| IdentifyingAddressFlag | Import assigns Y on new site | Not a package field; no fabricated header | SRC-CS-IMPORT |
