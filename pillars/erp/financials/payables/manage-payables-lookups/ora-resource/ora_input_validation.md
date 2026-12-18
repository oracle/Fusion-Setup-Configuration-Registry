# Payables lookup input validation

- Select the exact existing LookupType. Apply view application ID 200 when
  omitted and reject an explicit conflicting value.
- For an existing lookup type, allow updates to Meaning or Description only.
  Support reads, code creation and code edits. Block lookup-type creation and
  deletion of types or codes. Route explicit custom Standard lookup requests
  through the separate Standard task.
- Require a resolved code and reference set for code mutations. A new code key
  has at most 30 characters and must use Common Set (SetId 0). Reference Data
  Set is read-only on existing codes. Preserve exact keys and set on edits.
- Require nonblank Meaning of at most 80 characters when creating a code or
  setting Meaning. Description is optional and limited to 240 characters.
  Reject a type Meaning that belongs to a different type in the same view and
  language.
- Display Sequence accepts blank or an integer with up to 18 digits. Negative
  and duplicate sequences are allowed. Use Y/N for Enabled. Active dates are
  valid calendar dates; check their resulting order against retained values.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.INPUT | step | 10 | validate_input | valid->APLKP.LOOKUPS;missing_or_invalid->APLKP.ERROR | none | stop | Read or change only an existing seeded Payables type and its codes in view 200 |
