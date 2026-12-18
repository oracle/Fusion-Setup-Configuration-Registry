# Account Hierarchy Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_value_set_by_exact_code | Supplied source shape and topology validation passes and authentication is available, before generated defaults or ZIP creation | Value Set Code | /fscmRestApi/resources/11.13.18.05/valueSets?q=ValueSetCode='{ValueSetCode}'&fields=ValueSetId,ValueSetCode,MaximumLength,ValidationType,ValueDataType,ValueSubtype,ProtectedFlag&limit=2 | ValueSetId, ValueSetCode, MaximumLength, ValidationType, ValueDataType, ValueSubtype, ProtectedFlag | URL-encode and safely escape the supplied code; compare returned ValueSetCode case-sensitively and require exactly one exact match | ValueSetId; ValueSetCode; MaximumLength; ValidationType; ValueDataType; ValueSubtype; ProtectedFlag | No exact match: stop as nonexistent. More than one exact match: stop as ambiguous. Missing, nonnumeric, or MaximumLength outside 1 through 150: stop as catalog mismatch. |
| resolve_hierarchy_value_by_exact_value | Exact value set lookup passed, before defaulting or package creation | Value Set Code; each distinct hierarchy Value | /fscmRestApi/resources/11.13.18.05/valueSets/{ValueSetCode}/child/values?q=Value={ValueSetValue}&fields=ValueId,Value,SummaryFlag,EnabledFlag | ValueId, Value, SummaryFlag, EnabledFlag | URL-encode the path value and query value; compare returned Value case-sensitively and require exactly one exact match for every requested hierarchy Value | ValueId; Value; SummaryFlag; EnabledFlag | No exact match: stop as nonexistent. More than one exact match: stop as ambiguous. Missing SummaryFlag or EnabledFlag: stop as catalog mismatch. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| The request is unauthorized, forbidden, or unavailable | Stop before package creation, upload, or FBDI submission; report the authentication, authorization, transport, or Fusion API failure without exposing credentials. |
| A lookup returns one valid exact match | Retain its returned metadata as preflight evidence. Do not use either lookup to create, update, or delete a value set or child value, or to classify a hierarchy row as create or update. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.RESOLVE_VALUE_SET | step | 2 | reference_lookup | exact_match->HIER.RESOLVE_HIERARCHY_VALUES;no_match->HIER.FAILED;ambiguous->HIER.FAILED;invalid_metadata->HIER.FAILED;unavailable->HIER.FAILED | HIER.VALIDATE_INPUT | stop | A hierarchy candidate passed local validation |
| HIER.RESOLVE_HIERARCHY_VALUES | step | 3 | reference_lookup | values_resolved->HIER.VALIDATE_RESOLVED_INPUT;no_match->HIER.FAILED;ambiguous->HIER.FAILED;invalid_metadata->HIER.FAILED;unavailable->HIER.FAILED | HIER.RESOLVE_VALUE_SET | stop | Exact value set lookup passed |
