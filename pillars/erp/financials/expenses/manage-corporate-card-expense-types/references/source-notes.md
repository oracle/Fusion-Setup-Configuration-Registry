# Corporate card expense type evidence

The exact task seed launches ManageGenericLookupTF with mode=edit and lookupType=EXM_CARD_EXPENSE_TYPE. The selected scope is corporate card expense code maintenance under this existing fixed lookup. Card programs, feed mapping rules, expense-template mappings and other lookup types use separate tasks.

The reviewed import chain is appsLookupServiceAMImpl.java → appsLookupServiceAM.xml → LookupGenericVO.xml → LookupGenericEO.xml and Java validators. Parent type and translation VO/EO definitions, migration utilities, task/BO metadata, SetIdLookupVO, the generic lookup UI, its PageDef and task flows were also reviewed. The source register gives exact source URLs, IDs and branch. Implementation evidence used SOURCE-SNAPSHOT-147cfa7f931f Public documentation reviewed the latest available 26D topic/REST/EDM pages; environment release is recorded in project exports rather than embedded as a universal product assumption.

## Rule evidence crosswalk

| Task rule | Evidence IDs | Proven boundary |
|---|---|---|
| CARD.INPUT | SRC-CODE-ENTITY, SRC-CODE-ENTITY-JAVA, SRC-CODE-TRANSLATION-EO, SRC-TYPE-ENTITY | Field lengths, requiredness, enabled Y/N, sequence precision, nullable calendar dates and resulting date order |
| CARD.LOOKUPS | SRC-GENERIC-LOOKUPS-GET, SRC-SETS-GET, SRC-SET-RESOLVER, SRC-CODE-IMPORT-AM, SRC-LANGUAGE-GET | Supported read routes, portable set resolution and missing-set warning/skip |
| CARD.DEPENDENCIES | SRC-TASK-SEED, SRC-CODE-AM-DEFINITION, SRC-CODE-IMPORT-VO | Fixed parent scope and package/translation context |
| CARD.DEFAULTS | SRC-CODE-ENTITY, SRC-TASK-SEED, SRC-CODE-UI-VO | New enabled Y, fixed type; UI view default is not an import default |
| CARD.DESIGN | SRC-CODE-ENTITY, SRC-CODE-ENTITY-JAVA, SRC-TYPE-ENTITY, SRC-CODE-IMPORT-AM | Contextual uniqueness, set compatibility, seeded controls and the distinction between UI permission and import validation |
| CARD.GATE, CARD.ISSUES, CARD.READY | Active core.runbook and core.data-loader contracts | Preview, approval, result disclosure and no automatic retry; rules return validation results and cannot perform writes |

All 82 metadata attributes retain independent create/update contracts in field-contracts.json. Six additional prefixed parent-reference CSV columns are structural coordinates, not extra business inputs. Preserve all four exact template CSV member names, header order, widths and explicit trailing blanks. Lookup-type label CSV updates, including the previously proposed projection, are blocked after a live duplicate-create failure. Use only the separately declared existing-item label PATCH through the core Task Hook route; see lookup-type-label-updates.md.

## Important gaps

- Untouched seeded codes are filtered from FSM exports. An empty export never proves a code is absent. Generic REST code rows omit set identity and cannot independently resolve cross-set records.
- SourceLang is required for a new translation, but exact FSM propagation, reverse update and round-trip behavior are not qualified. Translation input is retained with an explicit blocker.
- Preserve application/module, configuration, security, reference-group, audit and DFF context during ordinary business edits. Requested changes need exact field-specific evidence; these fields are not globally declared unsupported.
- The allowed source branch did not index framework MigratorHelper or external LookupViewPVO definitions. Task-owned callers were reviewed. No alternative branch or guessed implementation was used.
- No CSV physical-delete route is qualified. End-dating is a business-field update.

No successful Fusion import, live rollback or persisted-state reconciliation is claimed. Empty current exports are explicitly bound to their evidence role and retain the lookup-identity boundary. See the project generation report for static checks and remaining live qualification; schema validity alone is not package-building or live readiness.
