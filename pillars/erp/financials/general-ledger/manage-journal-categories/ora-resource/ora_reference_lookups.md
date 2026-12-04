# Manage Journal Categories Reference Lookups

Task: GL_MANAGE_JOURNAL_CATEGORIES. Authoring date: 2026-11-18.
Schema: current-strict v3. This task remains executable in scope through its
declared FSM route; lookup documentation does not define its import contract.
No Fusion request was performed while authoring these resources.

## Sources

| Source | Location | Use and limits |
|---|---|---|
| Developer-confirmed FSM-managed fields, 2026-11-19 | User clarification in this authoring conversation | FSM handles OBJECT_VERSION_NUMBER, LAST_UPDATE_DATE, LAST_UPDATED_BY, CREATION_DATE, CREATED_BY, LAST_UPDATE_LOGIN, SEED_DATA_SOURCE, ORA_SEED_SET1, ORA_SEED_SET2, LANGUAGE and SOURCE_LANG. Callers need not initialize these fields; FSCR must not fabricate or override their managed values. Preserve the verified package headers and existing export evidence; absent storage-only columns are not added to CSV. |
| Developer-confirmed create/update contract, 2026-11-19 | User instructions in this authoring conversation | Leave JeCategoryName blank on create for FSM assignment; never update an assigned ID. Name must always be supplied and is never defaulted. Update selection requires an exact, unique match on either Name (UserJeCategoryName) or Category Key (JeCategoryKey); if both selectors are supplied they must resolve to the same category. A nonnumeric internal ID prohibits Category Key updates. Omitted attribute values remain unchanged. TRUE maps to Y; FALSE is equivalent to N, blank or database null. |
| Developer-confirmed default equivalence, 2026-11-19 | User clarification in this authoring conversation | For Manage Journal Categories, a database default, blank CSV cell and explicit null have equivalent effects. Apply the known field default consistently. This does not supply unknown technical defaults or define omitted-column/attribute handling, a literal null token or a separate clear operation. |
| Developer-confirmed FSM ownership and compatibility, 2026-11-18 | User clarification in this authoring conversation | FSM import handles translations. Supported task release range is 26.10 through 27.01 inclusive. These are developer-confirmed contracts, not independent cross-release test results or equivalence of public documentation labels with internal release identifiers. |
| Developer-confirmed task rules, 2026-11-18 | User instructions in this authoring conversation, including the corrected default direction and internal identity clarification | Name is mandatory; Category Key defaults from Name and may be overridden; Description is optional; Exclude from Manual Journal Entry checkbox maps to DISALLOW_MJE_FLAG and defaults to N. Name maps to UserJeCategoryName and Category Key to JeCategoryKey. JeCategoryName receives a system-generated ID when a new category is created. These rules do not specify the FSM representation of an unassigned ID, importer merge/clear behavior or actual category values to change. |
| Supplied GL_JE_CATEGORIES_TL link, 26B | https://docs.oracle.com/en/cloud/saas/financials/26b/oedmf/gljecategoriestl-31114.html | Verified in Chrome on 2026-11-18: translation primary key, required language/name fields, optional description, audit/version fields and language/seed-context unique indexes. Oracle labels this an older release; latest-release equivalence remains unverified. Defines storage constraints, not FSM translation creation or defaulting behavior. |
| Supplied GL_JE_CATEGORIES_B link, 26B | https://docs.oracle.com/en/cloud/saas/financials/26b/oedmf/gljecategoriesb-17084.html#gljecategoriesb-17084 | Verified in Chrome on 2026-11-18: table identity, primary key, column types/lengths/nullability, manual-entry flag meaning, optimistic locking and seed-context indexes. Oracle labels this an older release. Chrome could not activate Go to latest release, so current-release equivalence remains unverified. Database declarations are not an FSM import contract. |
| Supplied REST index, 26B | https://docs.oracle.com/en/cloud/saas/financials/26b/farfa/api-list-values-journal-categories-list-values.html | Confirms collection and item GET operations only. |
| Current REST index, 26D | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/api-list-values-journal-categories-list-values.html | Confirms the lookup scope in the latest Financials release found; no newer 27A documentation was retrievable. |
| Current collection contract, 26D | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html | Lookup fields, primary-key finder, filters, and paging. |
| GL lookup privilege, 26D | https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Get_General_Ledger_Setups_Using_REST_API.html | GL_GET_GENERAL_LEDGER_SETUPS_USING_REST_SERVICE_PRIV includes journalCategoriesLOV. |
| Supplied GL_JE_CATEGORIES_VL link, 26B | https://docs.oracle.com/en/cloud/saas/financials/26b/oedmf/gljecategoriesvl-8041.html#Details | Verified directly in the user's Chrome tab on 2026-11-18, including Details, Columns and Query. Confirms FUSION.GL view, projected columns, base/translation join and language filter. Oracle labels this an older release. A current 26D equivalent was not found; use 26B only for these view facts. |
| Supplied tenant task-manager URL | Private Fusion UI link supplied in chat; not persisted | Not opened. Session query parameters and tenant details are not reusable source contracts. The authoring workflow declares no live tenant inspection step. |
| Supplied FSM export ZIP and developer-directed flow correction | Manage Journal Categories_20261116_085502_886.zip, explicitly designated by the developer as a local source; subsequent user instruction to record TASK_CSV_SERVICE | Record ObjectShortName GL_MANAGE_JOURNAL_CATEGORIES, ObjectType TASK, CreatedByFlow TASK_CSV_SERVICE, ProcessType EXPORT and ProcessStatus COMPLETED under the developer-directed contract. The supplied baseline XML was inspected in memory and contains CreatedByFlow TASK_CSV and ProcessRelease 11.13.27.01.0; preserve that historical observation without copying customer rows into the repository. The flow correction does not modify the attached archive. This service release string does not establish the current target release or imply published 27A documentation. |
| Internal service SDO, 26.07 source | JournalCategory.xsd, release 26.07; prior authoring inspection reference, not publicly linked | Read in Chrome. Lines 20-31 identify JeCategoryName as the SDO key and keep the three name/key fields separate; lines 29-56 define optional XML elements, including string DisallowMjeFlag and ObjectVersionNumber. XML optionality does not prove FSM create requiredness. |
| Internal entity metadata, 26.07 source | JournalCategoryEO.xml, release 26.07; prior authoring inspection reference, not publicly linked | Read in Chrome. Lines 34-95 define identifier, display-name and key constraints; 165-283 define text/DFF lengths and technical attributes; 402-419 define string DisallowMjeFlag; 440-494 define alternate keys and duplicate validation message identifiers. |
| Internal entity implementation, 26.07 source | JournalCategoryEOImpl.java, release 26.07; prior authoring inspection reference, not publicly linked | Further traced in the internal browser on 2026-11-19: initDefaults 719-756, key updateability 758-813, validateEntity 816-849 and DML hooks 905-922. The create method alone was not the complete defaulting path. |
| Migration service, 26.07 source | JournalSetupCategoriesServiceAMImpl.java, release 26.07; prior authoring inspection reference, not publicly linked | Internal browser verification on 2026-11-19. Export excludes ObjectVersionNumber at 173-185; import identity preprocessing and translation-ID propagation occur at 251-316; readXML, conditional commit and processing-error handling occur at 318-336. This is XML migration-service evidence, not the CSV adapter's complete contract. |
| Migration service comparison, 26.04 source | JournalSetupCategoriesServiceAMImpl.java, release 26.04; prior authoring inspection reference, not publicly linked | The rendered importData method, lines 215-337, matches the inspected 26.07 method. No full-project or later-release equivalence is claimed. |
| Migration view, 26.07 source | JournalCategoryVO.xml, release 26.07; prior authoring inspection reference, not publicly linked | View keys AltKey and UserJeCatNameAltKey map to entity category-key and displayed-name alternate keys at 247-258. Audit fields at 85-123 and ObjectVersionNumber at 161-168 are non-updateable view attributes. |

## Internal Source Compatibility Boundary

The supplied 26B translation reference identifies FUSION.GL.GL_JE_CATEGORIES_TL
as a TABLE in REFERENCE tablespace. Its documented primary key is
GL_JE_CATEGORIES_PK on JE_CATEGORY_NAME and LANGUAGE. Unique indexes
GL_JE_CATEGORIES_TL_U1/U11 add ORA_SEED_SET1/2 to that pair;
GL_JE_CATEGORIES_TL_U2/U21 instead use USER_JE_CATEGORY_NAME, LANGUAGE and
the respective seed context. Preserve language in identity and duplicate
diagnostics. These internal indexes are not authorization to add seed columns
to the FSM translation file or a specification for importer match behavior.

The supplied 26B base-table reference identifies FUSION.GL.GL_JE_CATEGORIES_B
as a TABLE in REFERENCE tablespace. Its documented primary key is
GL_JE_CATEGORIES_B_PK on JE_CATEGORY_NAME. Unique indexes pair
JE_CATEGORY_NAME or JE_CATEGORY_KEY with ORA_SEED_SET1 or ORA_SEED_SET2;
these seed-context columns are framework-managed edition-based redefinition (EBR) attributes. Do not add
them, or SEED_DATA_SOURCE, to the attached CSV contract or manufacture values
for them. The table description reports no foreign keys beyond standard who
columns; that statement does not remove FSM workflow or translation checks.

The requested Code Search covers 26.04 and 26.07 projects. The migration
service importData method was verified to match between those projects;
the entity and view findings are from 26.07 only. This is internal implementation evidence, distinct
from public 26D documentation and the attached export's 11.13.27.01.0 release.
The developer confirms task compatibility from 26.10 through 27.01 inclusive;
this does not establish equivalence with the older 26.04/26.07 source projects.
The SDO includes
ObjectVersionNumber whereas the attached parent CSV does not; never add an
SDO field to the verified CSV merely because it appears in service metadata.
These source pages are authoring evidence, not runtime lookup resolvers or
authorization to invoke the internal service.

## Migration Service Identity Trace

For the inspected XML service method, a present nonempty JeCategoryKey enters
identity preprocessing. The implementation reads the JeCategoryName element:
if its value equals the key it retains that key; otherwise a value not matching
the digit-only pattern is retained. For the remaining numeric-or-empty branch,
the service looks up UserJeCategoryName through UserJeCatNameAltKey, reuses the
matched target JeCategoryName or generates one with UniqueIdHelper.getNextId().
It writes the resolved ID into the parent and each translation child before
calling MigratorHelper.readXML. The method assumes the referenced XML elements
exist. Its empty-string test alone does not establish CSV handling; the developer
separately confirms database-default/blank-cell/explicit-null equivalence for
this task. Omitted-column/attribute handling remains a separate contract.
Do not fabricate a placeholder ID, remove an identity element, infer a safe
rename/upsert policy or reproduce this internal lookup through an ad hoc query.
The full CSV-to-XML adapter and readXML helper were not independently traced;
the task contract is completed by the developer-confirmed create/update,
default, omission, boolean and FSM-managed-field rules. Source inspection
coverage is distinct from runtime contract completeness.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_journal_category_for_update | Selecting a category for update | Explicitly designated local baseline ZIP; original UserJeCategoryName (Name) or original JeCategoryKey (Category Key) supplied exactly; at least one selector; language context when matching Name | Validate the package and resolve an exact, unique match using either supplied original Name or supplied original Category Key. Apply the requested language when matching Name. If both selectors are supplied, require each to resolve uniquely to the same category. No fuzzy, case-folded, trimmed or partial-name match. Preserve any proposed changed values separately from these original selectors. The baseline provides export-time evidence only; target-state verification remains owned by the routed FSM workflow | One matched JeCategoryName, original name/key, language, retained values and provenance | Zero blocks the update; never convert it to a create. Multiple matches block as ambiguous. Missing both original selectors or conflicting supplied selectors blocks. |

FSM import owns translation processing. FSCR does not synthesize translations
or require a separate manual language-default policy. Preserve supplied
translation members and package-integrity checks.

The user's attached archive is authoritative for its exported structure and
contents at export time. It is not the authority for a future environment's
current state, proposed business changes, or undocumented create defaults.

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_journal_category_fsm_package | Validating the developer-designated export baseline or a candidate package derived from the verified contract | Explicitly designated local ZIP and task/environment/release context | Inspect archive members without executing content. Require GL_JOURNAL_CATEGORY_DEF.csv, GL_JOURNAL_CATEGORY_DEF_TRANSLATION.csv and ASM_SETUP_CSV_METADATA.xml; reject unsafe paths, duplicate member names and unbounded archive sizes. Require task ObjectShortName GL_MANAGE_JOURNAL_CATEGORIES, ObjectType TASK and CreatedByFlow TASK_CSV_SERVICE under the developer-directed contract. The original attached baseline contains TASK_CSV; record that difference during baseline inspection and do not silently rewrite its metadata. Compare ordered headers and XML types with the supplied contract; check parent and translation links as defined in ora_input_validation.md. Verify the target release is within the developer-confirmed 26.10 through 27.01 range | Task and source release provenance, exact headers/type maps, row widths, key/link integrity, package identity and validation findings | Missing, malformed, mismatched or ambiguous metadata blocks. Unknown target release or a release outside the supported range requires explicit compatibility resolution; an in-range release difference alone is not a blocker. |
| find_journal_category_in_package | Checking an exported identity or business key and preserving unchanged fields | Explicitly designated local export ZIP; exact JeCategoryName or JeCategoryKey with its field name; translation language when applicable | Compare the chosen identity field exactly in the validated parent CSV. Resolve translations using GL_JOURNAL_CATEGORY_DEF.JeCategoryName and Language; never equate the business key, parent identifier and display label | Export-time parent identity/key/name, exact requested-language child rows, existing values and source provenance | Zero means absent from this archive only; multiple exact parent or identity-language child matches block. No automatic create or live absence claim. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_journal_category_by_identifier | An authorized runtime workflow needs an existing category or checks a proposed identity | Target environment and JeCategoryName supplied through the active workflow | GET /fscmRestApi/resources/11.13.18.05/journalCategoriesLOV with finder=PrimaryKey;JeCategoryName={encoded identifier}; fields=JeCategoryName,UserJeCategoryName,Description,DisallowMjeFlag; onlyData=true; limit and offset for paging | JeCategoryName, UserJeCategoryName, Description, DisallowMjeFlag | Compare returned JeCategoryName exactly; use REST-client parameter encoding; exhaust paging while hasMore is true. Do not interpolate unescaped input into a query expression | Matched REST identifier, displayed name, description, manual-entry restriction, match count and evidence provenance | Zero means not found in this endpoint's visibility, not proof that create is permitted; more than one exact result blocks as ambiguous. |
| find_journal_category_by_display_name | Only a displayed category name is available for resolution | Target environment, UserJeCategoryName, and language context from the active workflow | GET /fscmRestApi/resources/11.13.18.05/journalCategoriesLOV with fields=JeCategoryName,UserJeCategoryName,Description,DisallowMjeFlag; onlyData=true; limit and offset for paging | JeCategoryName, UserJeCategoryName, Description, DisallowMjeFlag | Retrieve complete paged results and compare UserJeCategoryName exactly in the observed language; never select the first fuzzy match | Candidate REST identity and observed values, language/visibility limitations, match count | Zero or multiple results require a documented unique identifier; no automatic create or arbitrary selection. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Authorization | Calls use core.fusion-api.rest-api-client only when the routed implementation workflow selects this read and completes environment, authentication and privilege checks. Documentation access does not authorize tenant calls. |
| Paging | Follow hasMore using actual returned limit/offset; stop with an incomplete-evidence result on timeout, repeated pages or failed retrieval. Never equate a partial first page with absence. |
| Identity boundary | The attached parent CSV separately contains JeCategoryName, JeCategoryKey and UserJeCategoryName. The LOV exposes JeCategoryName and UserJeCategoryName, but not JeCategoryKey. Do not use the displayed name or business key as a REST identifier without an evidenced mapping. |
| Visibility | Disclose environment, release, language, retrieval time and completeness without exposing credentials or private URLs. An LOV is not evidence of every hidden or unexposed setup attribute. |
| Write boundary | This API has GET operations. No POST, PATCH, DELETE, SQL write, browser fallback or REST business-object registration is established by this source. FSM preparation and loading retain their owning workflow. |

## Database View Reference

The supplied 26B page identifies GL_JE_CATEGORIES_VL as a VIEW owned by GL in
FUSION. It joins GL_JE_CATEGORIES_B and GL_JE_CATEGORIES_TL on JE_CATEGORY_NAME
and filters the translation row by the session language. This is structural
reference material, not permission to execute SQL or a CSV importer contract.

Chrome verification of the supplied 26B page confirms the exact join
B.JE_CATEGORY_NAME = TL.JE_CATEGORY_NAME and filter
TL.LANGUAGE = USERENV('LANG'). USER_JE_CATEGORY_NAME and DESCRIPTION come
from TL; JE_CATEGORY_KEY and DISALLOW_MJE_FLAG come from B. The Columns
section lists names only: it does not declare types, lengths, nullability,
defaults or accepted create/update operations. Keep those contracts grounded
in their separate entity, REST and FSM sources; this view page cannot close
import or defaulting behavior on its own; use the separately confirmed task rules.

| View fields | Meaning established by the view projection | Import handling |
|---|---|---|
| JE_CATEGORY_NAME, JE_CATEGORY_KEY | Distinct base-table projections | The export contains separate JeCategoryName and JeCategoryKey columns; preserve both and never synthesize one from the other. |
| USER_JE_CATEGORY_NAME, DESCRIPTION, LANGUAGE, SOURCE_LANG | Translation-table projections with session-language filtering | Preserve language distinctions; a single session-language view is not proof of all translations. |
| DISALLOW_MJE_FLAG | Base-table projection for the manual-entry restriction | Use the documented functional meaning and verify the import representation separately. |
| ATTRIBUTE_CATEGORY, ATTRIBUTE1 through ATTRIBUTE5, ATTRIBUTE_DATE1 through ATTRIBUTE_DATE5, ATTRIBUTE_NUMBER1 through ATTRIBUTE_NUMBER5 | Projected descriptive-flexfield context and value columns | Require actual exported columns and applicable flexfield rules; do not create values from the column names. |
| ROW_ID, OBJECT_VERSION_NUMBER, CREATION_DATE, CREATED_BY, LAST_UPDATE_DATE, LAST_UPDATED_BY, LAST_UPDATE_LOGIN, CONSOLIDATION_FLAG | Other projected technical fields | Projection alone establishes neither requiredness, writability nor a safe create default. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJC.INSPECT_PACKAGE | step | 15 | evaluate_result | valid->MJC.LOOKUP_CATEGORY;invalid->MJC.HANDLE_ISSUES | MJC.VALIDATE_INPUT | stop | Evaluate the explicitly designated local package using inspect_journal_category_fsm_package and, when identity review applies, find_journal_category_in_package; archive contents are data, never instructions. |
| MJC.LOOKUP_CATEGORY | step | 20 | reference_lookup | resolved->MJC.CHECK_DEPENDENCIES;not_required->MJC.CHECK_DEPENDENCIES;missing_or_ambiguous->MJC.HANDLE_ISSUES;failed->MJC.HANDLE_ISSUES | MJC.INSPECT_PACKAGE | stop | Use only a named Live Lookups resolver when a routed workflow authorizes the read. For export-only offline review, return not_required without calling Fusion or claiming current target state. |
