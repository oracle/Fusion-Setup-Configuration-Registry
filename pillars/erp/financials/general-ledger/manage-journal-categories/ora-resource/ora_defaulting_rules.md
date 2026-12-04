# Manage Journal Categories Defaulting Rules

The supplied lookup API and attached export define response/package fields,
not importer defaults. The export XML provides string/dateTime/decimal types.
The developer confirms that a database default, a blank CSV cell and an
explicit null have equivalent effects for this task. Apply the established
field default consistently to these cases. Omitted attribute values are a
separate developer-confirmed case: preserve the existing value on update.

The internal 26.07 JournalCategoryEOImpl.java create method delegates to the
base class, but further tracing found initDefaults and validateEntity hooks.
At 719-756, initDefaults assigns UniqueIdHelper.getNextId().toString() when
session user data contains JOURNAL_CATEGORY.SEED_DATA_FLAG equal to Y.
At 816-849, validateEntity fills a null or trim-empty category key from the
displayed name before superclass validation; this hook is not restricted to
new rows. These findings do not establish every inherited or CSV-adapter default.

The supplied 26B base-table page establishes the stored manual-entry flag's
meaning, as captured in ora_input_validation.md. It contains no Default
column or documented default expression. The developer's separate confirmation
establishes default/blank/null equivalence; the later update contract confirms
omitted values remain unchanged. Neither supplies undisclosed technical defaults.

The supplied 26B translation-table page defines LANGUAGE and SOURCE_LANG
separately. The developer confirms that FSM import handles translations;
FSCR requires no separate manual language-default or translation generation
policy. Preserve exported values without synthesizing language rows.

## Standard Defaults

The developer explicitly confirmed the two business defaults below on
2026-11-18. Apply them to unspecified values when preparing a new category;
retain explicit user values. They do not authorize resetting an existing
category when an update omits a field. Requiredness and length checks remain
owned by ora_input_validation.md. These are FSCR task preparation rules,
not a claim that an unpopulated FSM CSV will receive the same defaults.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Database default / blank CSV cell / explicit null | Equivalent effective result under the developer-confirmed task contract. Use the established field default; do not invent an unknown default value or serialize the literal text null without a format contract | Default resolution for Manage Journal Categories | No | |
| UserJeCategoryName (Name) | No default. Always require an explicitly supplied nonblank value; never copy Category Key into Name | Create/update preparation | No | |
| Omitted attribute value | Preserve the existing value; omission does not apply a create default, reset a checkbox, blank a field or clear a description | Update preparation | No | |
| JeCategoryKey (Category Key) | Copy the exact supplied UserJeCategoryName (Name) when Category Key is unspecified, null or whitespace-only; preserve a nonblank explicit key override. Do not truncate. Developer rule is corroborated by entity validateEntity at 816-849 | New-category preparation; validate the effective key against input validation after defaulting. Existing-key changes also require the design gate | No | |
| DisallowMjeFlag (Exclude from Manual Journal Entry checkbox; database DISALLOW_MJE_FLAG) | N, corresponding to unchecked, when defaulted, supplied as a blank CSV cell or explicit null; preserve a non-null explicit checkbox value using the mapping in input validation | Task field default resolution; omission from an update remains distinct from supplying blank/null | No | |
| FSM-managed technical and language fields | FSM handles OBJECT_VERSION_NUMBER, LAST_UPDATE_DATE, LAST_UPDATED_BY, CREATION_DATE, CREATED_BY, LAST_UPDATE_LOGIN, SEED_DATA_SOURCE, ORA_SEED_SET1, ORA_SEED_SET2, LANGUAGE and SOURCE_LANG. No caller initialization or FSCR-generated value is required. Keep existing CSV headers; do not add storage-only fields | Create/update preparation and FSM execution; developer-confirmed ownership | No | |
| FSM flag representation | TRUE maps to Y; FALSE maps equivalently to N, blank or database null. Use N for an explicit false CSV value. Omission on update preserves the prior value | Translating boolean values into an import candidate; developer-confirmed mapping | No | |
| JeCategoryName (internal identifier) | Leave blank for a new category; FSM assigns the ID. Never change an assigned ID, generate it in FSCR or derive it from Name/Key | New-category creation or existing-identity preservation | No | |
| Translation initialization | Managed by FSM import, as confirmed by the developer; no FSCR language default or manual translation generation is required | FSM import preparation and handoff; retain supplied translation members and package integrity | No | |

## Export Preservation Boundaries

| Observation | Required handling |
|---|---|
| Supplied export has blank DFF, ConsolidationFlag and DisallowMjeFlag cells | Preserve observed blanks when retaining unchanged source fields; never use them as universal create defaults or proof that those attributes are unused in another environment. |
| Source audit columns contain values | Preserve export evidence for comparison; FSM owns audit initialization and updates. Do not copy another record's audit values as defaults or manufacture replacements. |
| Parent and translation records carry displayed names and descriptions | Preserve their language-specific values and nonrequested translations; do not synthesize a translation or assume description mandatory status from populated samples. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJC.CHECK_DEFAULTS | step | 40 | apply_default | resolved->MJC.ENFORCE_DESIGN;unresolved->MJC.HANDLE_ISSUES | MJC.CHECK_DEPENDENCIES | stop | Apply confirmed defaults, preserve omitted update values and delegate managed fields to FSM; report invalid or missing runtime inputs without inventing values. |
