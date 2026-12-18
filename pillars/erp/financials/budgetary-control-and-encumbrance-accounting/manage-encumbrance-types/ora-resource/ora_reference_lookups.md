# Encumbrance Type Reference Lookups

All resolver mechanics belong here. These are read-only operations through
core.fusion-api.rest-api-client, using core-managed authentication and the
selected target. A lookup path is not authorization for a write.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_encumbrance_types | Create, update, duplicate check or post-load read | Current selected target and explicit language context; exact input names and optional codes | GET /fscmRestApi/resources/11.13.18.05/encumbranceTypesLOV; onlyData=true; fields=EncumbranceTypeId,EncumbranceType,EncumbranceTypeCode,Description,EnabledFlag; limit=500; offset=0; REST-Framework-Version=9; follow all pages | EncumbranceTypeId,EncumbranceType,EncumbranceTypeCode,Description,EnabledFlag,count,hasMore,limit,offset | Complete unfiltered read including disabled records; compare exact strings locally, without trim or case-fold; index both name and code in the explicit language context; retain ID to correlate matches; do not use EnabledRowFinder for absence checks | Existing rows and name/code indexes; matched opaque ID, exact code, localized name, description, boolean flag; read completeness and language context | Complete zero rows means absence; multiple matches or name/code resolving to different IDs block; failed, truncated or unauthorized reads mean unknown rather than absent |
| resolve_installed_languages | Translations requested or language context needs resolution | Current selected target; supplied Language and SourceLang; requested locale | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage; $limit=100; $offset=0; follow all pages through core REST routing to boss-rest_client.py | languageCode,languageTag,description,installed,activationStatus; pagination metadata | Match exact application languageCode; FSCR eligibility requires installed B or I and activationStatus ACTIVE; source-language default requires exactly one eligible B row; languageTag supplies the HTTP locale, not the CSV code | Eligible language codes, corresponding language tags, single base language code and read completeness | Missing or ineligible requested code blocks; ambiguous base language blocks a default; read failure is unresolved, never silently substitute US or English |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Pagination | Require a valid collection, advance by actual returned page size, stop only with explicit complete pagination; repeated pages, missing completeness signals, truncation or transport failure block absence claims |
| Translation and name checks | Repeat the encumbrance-type read in each relevant installed locale using Accept-Language with its resolved languageTag; retain code/ID correlation and requested locale; a fallback name alone does not prove a translation exists |
| Read-only LOV boundaries | All LOV fields are read-only. No POST, PATCH, DELETE or writable BOSS URL is derived from them |
| Preferred duplicate read succeeds | Use it as sufficient existence evidence; do not request an additional full-data export merely to repeat the duplicate check |
| Preferred read fails or cannot answer required preservation fields | Record the exact failure or field-coverage gap; route a fresh exact-task same-target full-data export through shared.setup-export.task-level-export with its normal approval gate; inspect completion, native metadata and complete rows before using it |
| Complete full-data export has zero rows | Record absence when exact-task, target, process completion and archive validity are established; zero rows are not an export failure |
| Template-only export | Establishes schema and native metadata only; it never proves existence, absence or reference eligibility |
| Full-data language coverage | Use explicit Language and SourceLang rows to establish child coverage; correlate package parent names and code/ID carefully; do not collapse all languages into a single display-name index |
| DFF metadata gap | The context LOV alone cannot prove segment-to-AttributeN mapping or value eligibility. Do not guess the DFF code, application ID, deployed label, value-set endpoint or a private API |
| No historical substitution | Resolve from current live sources or an explicitly selected compatible current context. Previous validation reports, cached baselines and earlier chat outcomes are not live reference evidence |

## Sources and Authority

- [Published 26D encumbranceTypesLOV GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-encumbrancetypeslov-get.html): supported public ADF fields and collection read contract. Exact localized data reads with Accept-Language are observed target behavior; locale fallback and child coverage still require verification.
- [Published 26D installedLanguage GET](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-languages-views-installedlanguage-get.html): BOSS language reference contract. B/I plus ACTIVE is this skill's FSCR eligibility policy, not a claim that native import rejects every other code.
- [Published 26D Encumbrance Type business object](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreAccountingSetup_EncumbranceType.html): encumbranceTypesExtract is an extract view, not a supported mutation route. No implementation-source BOSS service mapping is available here.
- [Published DFF context GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-flexfnddffdescriptiveflexfieldcontexts-get.html): context reference only, insufficient for a full DFF value contract.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.REFERENCES | step | 30 | reference_lookup | passed->ENC.RESOLVED_DEFAULTS;failed->ENC.DIAGNOSE | ENC.DEFAULTS | stop | Resolve existing types always; resolve installed languages only when required by its Runs When condition; no applicable conditional lookup is recorded as not applicable |
