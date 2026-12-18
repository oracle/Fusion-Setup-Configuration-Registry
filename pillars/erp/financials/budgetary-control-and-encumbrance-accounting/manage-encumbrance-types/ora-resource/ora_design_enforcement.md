# Encumbrance Type Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve intent | Compare explicit create/update intent with complete current identity evidence |
| 2 | Resolve collisions | Check code and language-specific name identity without normalization |
| 3 | Protect updates | Limit update to one stable resolved identity and preserve omitted values |
| 4 | Establish validation result | Return evaluated issues and changes to Task Hook; success here does not authorize or complete an import |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error | find_encumbrance_types | Exact name in the relevant language or supplied code already exists, including disabled rows | Report existing identity; require explicit update intent or a distinct new identity | No automatic update or re-enable |
| Update | Error | find_encumbrance_types | No exact existing row, inconsistent name and code, or multiple candidates | Resolve one existing custom type and preserve its exact name and code | No automatic create |
| Identity change | Error | find_encumbrance_types | Request changes existing code or base name, or assumes CSV migration keys from database keys | This generic import contract supports stable-name/stable-code updates; stop rename or rekey until a source-backed native migration contract is established | No automatic rename, rekey or delete |
| Seeded type change | Error | find_encumbrance_types | Requested seeded/system-managed change lacks explicit product-supported editability evidence | Preserve system-owned setup and resolve product support for the requested field | No inferred editability from LOV visibility |
| Translation create/update | Error | find_encumbrance_types | Duplicate translated name for a different ID in the same language or missing per-language coverage for update preservation | Compare exact name within each language; preserve existing translations unless explicitly changed | No automatic overwrite of another identity |
| Translation language eligibility | Error | resolve_installed_languages | Requested Language or SourceLang is not eligible or remains unresolved | Resolve eligible application language codes before preview | No automatic activation or substitution |
| Conflicting explicit source-language intents | Error | resolve_installed_languages | The request explicitly supplies different descriptions for the base row and its base-language child | Resolve the single intended source-language value before preparation; do not choose one silently | No automatic precedence between conflicting explicit values |
| DFF or translation values omitted on update | Error | find_encumbrance_types | Complete-row import could clear values that current reads do not expose | Obtain qualified fresh full-data coverage for omitted fields or explicit complete replacement intent; show the resolved field diff | No silent clearing |
| Supplied invalid value | Error | | Input validation failed even if native import may accept, coerce or ignore it | Correct the field before preview; distinguish FSCR policy from documented native rejection | No silent coercion beyond true/false to Y/N |
| Import preview | Error | | Artifact differs from the evaluated and previewed final archive, or an evaluated failure remains unresolved | Rebuild validation and approval for the exact new digest through normal Task Hook and Data Loader contracts | No approval reuse |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_encumbrance_types | Create/update and post-load comparison | Exact name, code, opaque ID, description, flag, locale and complete read evidence | ora_reference_lookups.md |
| resolve_installed_languages | Translations or locale resolution | Eligible codes, source language and language tags | ora_reference_lookups.md |

Published physical keys differ from package links. The
[26A base-table topic](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/glencumbrancetypesb-27802.html)
identifies an ID primary key and code uniqueness in internal seed contexts; the
[25D translation-table topic](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/glencumbrancetypestl-23524.html)
identifies ID plus Language and translated-name uniqueness within language and
seed context. Individual latest-release replacements were not located. Internal
seed-set columns are not user inputs. These table keys do not prove FSM upsert
or rename semantics. Rejecting conflicting identity and restricting updates to
stable names/codes are FSCR policy. Observed form duplicate errors are
case-sensitive; do not generalize them into cross-language name uniqueness.
Native stable-name/stable-code updates have been observed to preserve the
existing ID while changing the flag, clearing the description and replacing
translated text. This does not establish rename or code-change matching.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.DESIGN | step | 70 | design_enforcement | passed->ENC.VALIDATED;failed->ENC.DIAGNOSE | ENC.PREPARED | stop | Evaluate every applicable design rule before preview |
