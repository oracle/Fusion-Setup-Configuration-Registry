# Manage Intercompany Exceptions Reference Lookups

The populated native FSM export is the authority for existing associations and CSV shape. Legal-entity existence is established by live REST. Task Context supplies routing identity, not Fusion setup truth. Evaluate the captured native source records supplied by Data Loader; do not approve a separately reread version of a mutable input file.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| select_association_baseline | Before package preparation and again against captured native sources before preview | Same-target completed populated export receipt; baseline ASM_SETUP_CSV_METADATA.xml and XLE_ASSOCIATION.csv; canonical ordered pairs; captured native source and proposed row diff | Require native TaskCode XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES, BO XLE_ASSOCIATION, /AssociationDataVO/AssociationDataVORow, exact 40-column contract, original metadata bytes and complete export provenance. Verify RELATED_LEGAL_ENTITIES rows map consistently to AssociationTypeId 10006. Select only that context and exact subject/object identifiers. Zero matches means absent; one is the existing row; multiple historical matches block this version. Compare proposed package rows to the planned changes; reject unrelated rows or metadata/header drift | Verified baseline/template; original XML; per-pair absent/existing state; existing EffectiveFrom, EffectiveTo and DFF/business values; proposed diff; provenance | Missing context/type evidence, incomplete export, wrong environment/task/BO or ambiguous history blocks. Zero requested pair matches is valid create evidence only after the complete baseline has been validated |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_legal_entity | Once per distinct supplied identifier/name in the requested batch | subject_identifier/object_identifier preferred; otherwise exact subject_name/object_name | /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV with q=LegalEntityIdentifier='<escaped identifier>' or q=Name='<escaped name>', onlyData=true, limit=100, offset=0 | LegalEntityId,Name,LegalEntityIdentifier,EffectiveFrom,EffectiveTo,PartyId | Exhaust hasMore/offset pagination and filter exact matches; require one distinct legal entity. If both name and identifier were given, both must match that row. Never substitute PartyId or a guessed identifier. Retain null legal-entity date bounds as unspecified; evaluate nonnull bounds against the requested interval | Canonical Name and LegalEntityIdentifier for each side; LegalEntityId and date bounds as validation evidence only; identifiers map to LeIdentifierSubject and LeIdentifierObject | Zero is not found; many is ambiguous. Ask for a unique identifier. Authentication, transport or schema errors are errors, not zero matches |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live lookup is selected | Use the shared Fusion REST client through Task Validation; GET only. REST-Framework-Version: 9 for the core client; resource version remains 11.13.18.05 |
| Query contains apostrophes or URL-reserved characters | Escape Fusion string literals and let the client encode query parameters; never concatenate user text into a URL |
| Pagination | Advance offset by returned items until hasMore=false; reject malformed/repeated pages. Do not decide uniqueness from a truncated first page |
| Lookup succeeds | Record endpoint, exact lookup key, cardinality, mapped values, time and sanitized response evidence in the project |
| Cached-token 401/403 | Delegate one eligible refresh and read retry to authentication/client; final rejection blocks with auth/authz classification |
| Read-only transient failure | Apply the core client's bounded read retry; record attempts. All other failures stop with the actual diagnostic |
| Existing-state lookup requested | Use the declared FSM export stage, not an invented intercompany-exception REST endpoint. This lookup node reads its completed artifact; it does not submit exports or imports |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.LOOKUPS | decision | 30 | reference_lookup | resolved->ICEX.DEFAULTS;blocked->ICEX.ISSUES | ICEX.DEPENDENCIES | stop | Resolve identities and verify native association evidence |
