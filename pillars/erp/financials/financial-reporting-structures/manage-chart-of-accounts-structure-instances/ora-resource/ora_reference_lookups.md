# Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_chart_of_accounts | Before any FSM export, package, or create | COA Name and StructureInstanceCode; preserve a supplied code, otherwise derive StructureInstanceCode from COA Name by replacing spaces with underscores | GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV?q=Name='{COA Name}' or StructureInstanceCode='{StructureInstanceCode}'; required header REST-Framework-Version: 9 | Name, StructureInstanceId, StructureInstanceCode, StructureInstanceNumber, Description, EnabledFlag | Match either exact Name or exact StructureInstanceCode; zero matches means absent; exactly one means compare the existing definition | Existing instance identity for detail lookup when matched | On a successful, complete lookup with zero matches, continue to COAINS.DEFAULT for creation preparation through the declared workflow and its validation and approval gates. Compare one match, including any name/code difference, before continuing. Stop on ambiguity or a failed or incomplete lookup; never treat a lookup failure as absence. |
| get_chart_of_accounts | A unique StructureInstanceId was found | StructureInstanceId | GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV/{StructureInstanceId} | Name, StructureInstanceCode, StructureInstanceNumber, Description, EnabledFlag | Exact ID | Existing instance detail | Stop if the detail response is unavailable |

## Operation comparison

For UPDATE_SHORTHAND_FLAG, a missing target is a blocker, never the creation absent transition. A unique match routes to COAINS.COMPARE. For CREATE, an equivalent existing definition takes create_match; differences block for a separate decision. For UPDATE_SHORTHAND_FLAG, read_shorthand_flag must first match explicit expected-current: equal desired/current takes no_change; differing valid Y/N takes change. Missing or ambiguous evidence blocks without inventing an outcome.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_shorthand_flag | UPDATE_SHORTHAND_FLAG after exact existing lookup | Environment, key flexfield/application and exact instance code | Read ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.csv from the approved fresh completed same-task FSM export | Identity columns, ShorthandAliasEnabledFlag and preservation fields | Exactly one full identity match; flag is Y or N | Current flag and baseline fingerprint | Stop on absent, duplicate, incomplete or unsupported evidence. LOV omits this flag; never infer it from an import package. |
| get_shorthand_kff_deployment_state | Post-load deployment preflight/status after saved flag verification | Exact environment, parent ApplicationId and KeyFlexfieldCode; URL-encode code | GET /fscmUI/applcoreApi/latest/flexfields/metadata/getDeploymentState/{application_id}/KFF/{url_encoded_flexfield_code} through core.fusion-api.apps-common.key-flexfields and core.fusion-api.rest-api-client | jobId, jobStatus, deploymentStatus, validationStatus, validationReport, deploymentErrorMessage and returned links when present | Same resolved environment/application/KFF; only deploymentStatus=DEPLOYED establishes deployed state | Deployment evidence separate from saved flag evidence | Preserve active/failed/ambiguous status and missing fields; stop or resume only through the owning core workflow. Never infer the saved flag, deploy from Task Hook validation or retry a POST to obtain status. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COAINS.LOOKUP | decision | 4 | reference_lookup | absent->COAINS.DEFAULT;match->COAINS.COMPARE | COAINS.READY | stop | Always; absent allowed only for CREATE |
| COAINS.COMPARE | decision | 5 | evaluate_result | create_match->COAINS.DONE_MATCH;no_change->COAINS.DONE_NOOP;change->COAINS.UPDATE_DIFF | COAINS.LOOKUP | stop | One exact existing instance; apply operation comparison |
