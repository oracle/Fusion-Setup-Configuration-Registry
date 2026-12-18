# Resolve pricing band records

## Local Lookups

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|
| pricing_band_identity | Comparing a proposed change with a fresh exact-task export | Parent Name and entity-specific fields | Read the three template-matched members | Header by Name. Detail by parent Name, SegmentValue, CurrencyCode and MappingSetValue. Translation by parent Name and Language. Compare the full tuple including blank components. | One existing record for an update | Report a missing update target or ambiguous matches. A missing match alone does not authorize a create. |

## Import service resolution

The service uses the target environment's header ID for detail and translation associations. The portable parent reference is ORA_VRM_PRICING_DIM_BAND_HDR.Name. Preserve blank currency and mapping-set components in their original positions. Changing a key changes which row can match. Avoid treating a key change as an ordinary field update.

For a detail with a nonempty ValueSetCode, importData takes the first value set matching that code. With a matching set and nonempty Value, it searches using ValueSetId, IndependentValue and Value. Whitespace-only IndependentValue maps to null. Provide the IndependentValue element, including an explicit blank when applicable. The implementation reads the element directly. On a match it sets SegmentValueId. When either search returns no row, this hook leaves that ID untouched. Later validation determines the outcome. Never manufacture an ID or transfer a source environment ID.

The service calls updatePrimaryKeysInXML first for the header and then for the detail, using their entity alternate keys. It passes the nested document to readXML through the header. The translation entity has a composite primary key and participates as a child. Independent translation upsert and missing-key behavior require separate qualification.

### Set-band mapping and list selection
The UI returns a cached mapping name first. With an uncached name and a mapping code, it checks for a usable rowset and finds the code by key. A missing match yields a blank name. The header configures the mapping provider at runtime. LOOKUP uses code and meaning within the lookup type. VALUE_SET uses configured columns and source for TABLE validation, and the set's values for other validation types. A missing TABLE configuration yields an empty provider. Resolve child lookups in the authorized parent context. The UI can fall back to the current header when its parent link is absent.

Initialized and new rows select enabled values active on the requested day, including both date boundaries. Existing rows use the all-values provider. Both use optional value-set ID or value ID criteria. Modified and new row status icons are presentation state. Setting SourceType clears an existing SourceName even when the type is assigned the same value. Only exact VALUE_SET selects the value-set list. Edit initialization can iterate child rows and reset provider queries and caches.

Evidence: 27B FPH design workbook, Band Value Rules v68 rows 2–8 and 12.

### Workbook example map

All 22 examples in **Band Value Tests v68!A2:F23** are unexecuted UI/model acceptance designs. The four declarative plans in **Rule Test Matrix!A2:H5** have zero concrete predicate vectors. Local package regressions exercise matching, validation and preservation. Request 276119 supplies live evidence for a header Description update and its observed US mirror. These evidence sets apply to the same unchanged guidance on both forward ports.

| Workbook cases | Expected observation |
|---|---|
| PB68-T01 through PB68-T04 | Use the cached name first. A cache miss with a code requires a rowset with hasNext before findByKey. A false cursor guard skips even a key present elsewhere. A match returns its first name. A miss leaves the name blank. |
| PB68-T05 through PB68-T07 | The placeholder query supplies no global domain. Bind the provider to its parent and source type. TABLE configuration, lookup and non-TABLE value sets use their own predicates. Missing TABLE configuration yields the empty placeholder provider. |
| PB68-T08 through PB68-T10 | A linked parent wins over the current header and stored slot. The UI can fall back to its current header. If both parents are absent the fallback is unguarded. A stateless read requires the full authorized parent identity. |
| PB68-T11 and PB68-T12 | NEW and MODIFIED select the status icon. INITIALIZED and NEW select the first LOV, other states the second. This getter selects by state even when a setter assigned a switch slot. |
| PB68-T13 and PB68-T14 | The new-row provider tests enabled status and inclusive active dates. The existing-row provider uses all values. Value-set ID and value ID are optional OR criteria. Runtime authorization still applies. LOV selectability does not restrict stored setup rows. |
| PB68-T15 and PB68-T16 | Assigning the same source type still clears a populated source name. Only exact VALUE_SET selects the value-set switch, including when evaluating null or differently cased input. |
| PB68-T17 through PB68-T19 | Manual creation defaults the start date and, for amount, looks up corporate currency. Prepopulation skips a missing set and attempts one child per fetched value under the current parent. See the [manual defaults](ora_defaulting_rules.md). |
| PB68-T20 | The AM beforeCommit comments supply no active validation. See the [header posting and detail checks](ora_input_validation.md). |
| PB68-T21 and PB68-T22 | Edit initialization can dereference a missing current header after its guard. For a proposed multi-parent read, use stable keys and one parent-scoped value relation for output, predicates, ordering and count before pagination. Stateful edit/create helpers cannot supply that read contract. |

### Mapping-provider and edit initialization boundaries

Bind the mapping provider to a trusted, typed registration for the full parent scope. Reject caller-supplied SQL and FROM clauses. The captured LOOKUP and non-TABLE query strings add no enabled, date, application or set filter of their own beyond their documented lookup-type or value-set selection. Effective view predicates, configuration and authorization can still restrict the result. Apply the active-date rules to the active-value LOV where declared.

In VALUE_SET edit initialization, the method queries one view-object usage and reads another accessor usage. Qualify their synchronization and launch order before drawing conclusions about returned values. See **Band Value Rules v68!C3:D4 and C12:D12**.

### Proposed read contracts by field

Use the [design workbook](https://oracle.sharepoint.com/teams/ERPMEngineering/_layouts/15/Doc.aspx?sourcedoc=%7BB501830D-B4D1-40B9-BF6A-D74693E1A0FB%7D) version 14.0, item revision 16, as the field-level reference for both 27A and 27B. For each of the 50 occurrences in **Search and Sort!A2:U51**, join column A (Field ID) to **Current Query Contracts!A2:D51** and read the full contract in column D. Use the Field ID because an attribute name can recur under different business-object roles. Columns G:M in Search and Sort distinguish model flags from captured UI declarations. Columns N:Q give proposed filter states, operators, sort states and directions. For example, Description has a proposed scalar filter and same-scalar ordering (N6:Q6). The same-row facet _FLEX_ValidationDate requires runtime segment metadata and has no static public sort (N45:Q45).

For the proposed read service in **Read Query Design!B4:B9** and **Authorization Design v18!B4:B6**, apply the following sequence:

1. Authenticate the caller or delegation, resolve the trusted policy registration, and validate the request against the canonical descriptor. Reject client overrides of context, source identity or policy.
2. Check both the task facade capability and the source resource/action. Resolve the permitted BO operation and its complete owner/ancestor path within the fixed task scope.
3. Obtain the registered application's row-policy decision: deny, empty authorized scope, or a versioned scoped plan. Missing policy or context cannot grant access. Authorize each projected, filtered or sorted field, reference and derived operand before planning or counting, including runtime flexfield restrictions.
4. Intersect the authorized scope with the user's predicate for rows, counts, expansions, child reads and reference lookups. Recheck the effective policy version before returning results where supported, mask unavailable metadata consistently, and release source context on every exit.

These are proposed read contracts. The task's qualified FSM operation remains the existing-header Description update.
