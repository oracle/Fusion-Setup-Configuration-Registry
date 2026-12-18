# Input Validation

## Required Groups

Original instance/override design groups apply to CREATE. UPDATE_SHORTHAND_FLAG uses its exclusive group and preserves existing design rather than reapplying creation requiredness/defaults.

| Requirement Group | Accepted Fields | If Missing | How to Resolve |
|---|---|---|---|
| Instance identity | COA Name or StructureInstanceCode | Block | Derive StructureInstanceCode from COA Name with spaces replaced by underscores |
| Required instance attributes | KeyFlexfieldCode, ApplicationId, StructureInstanceCode, StructureInstanceIdentifier, Name, EnabledFlag, DynamicCombinationCreationAllowed, ShorthandAliasEnabledFlag, StructureCode | Block | Derive StructureInstanceIdentifier from StructureInstanceCode using the documented normalization rule; apply workbook constants or referenced structure values for the remaining fields, then report the source |
| Required override attributes | KeyFlexfieldCode, ApplicationId, StructureInstanceCode, SegmentCode, RequiredFlag, DisplayFlag, BIEnabledFlag, QueryRequiredType, ValueSetCode | Block only when an override is requested | Derive only from complete export, workbook, or referenced setup |
| Structure and value-set readiness | Verified structure identity and exactly one compatible ValueSetCode with datatype and MaximumLength for every inherited or override segment | Block | Resolve the referenced structure and value-set metadata before package generation. |
| Import contract | Complete same-task FSM CSV export and ASM_SETUP_CSV_METADATA.xml | Block | Obtain complete same-task export; template-only output is supplementary only |
| Exclusive flag update | UPDATE_SHORTHAND_FLAG, exact existing identity, desired Y/N, expected-current Y/N, approved fresh completed same-task baseline and local difference audit | Block | Resolve exact target and compare exported flag; follow the Markdown-owned exclusive preparation procedure in ora_bulk_intake.md; never fall back to CREATE |

## Field Validation

| Check | What Happens |
|---|---|
| COA name | Reject values longer than 30 characters. |
| StructureInstanceCode | Reject values longer than 30 characters, including codes derived from COA Name. |
| StructureInstanceIdentifier length | Reject values longer than 30 characters after validating or deriving the identifier. |
| StructureCode | Reject values longer than 30 characters. |
| Segment name | Reject values longer than 30 characters. Do not modify the supplied name. |
| SegmentCode | Reject values longer than 30 characters. |
| Segment length | If supplied, require the segment value length to be a numeric integer from 1 through 150. Otherwise inherit MaximumLength from the referenced value set; that upstream value defaults to 6 only when no explicit segment length was supplied. |
| Delimiter | Allow only exclamation mark, asterisk, plus sign, hyphen, period, colon, equals sign, caret, tilde, or vertical bar. |
| StructureInstanceIdentifier | Require a nonblank identifier. Derive it from StructureInstanceCode by uppercasing the first letter and lowercasing all remaining letters when the code contains only letters and digits. When a special character occurs, remove it and uppercase the immediately following letter; lowercase all other letters and preserve digits. Reject the derivation when the code is blank or a special character is not immediately followed by a letter. Validate an explicitly supplied StructureInstanceIdentifier against the same rule before package generation. |
| Segment default-value datatype | When an instance segment default is supplied, require DefaultType and resolve the referenced value-set datatype. For a numeric value set, use DefaultValueNumber and leave DefaultValue blank; for a nonnumeric value set, use DefaultValue and leave DefaultValueNumber blank. Reject conflicting or simultaneously populated default-value fields. |
| Vague create request | Propose Company, Cost Center, Account, and Intercompany; ask for COA identity, confirmation or revision of the proposed set, segment lengths, and any additional user-designed segments. Do not create artifacts, value sets, or values before confirmation. |

### Shorthand flag checks

| Check | What Happens |
|---|---|
| Shorthand flag domain | Accept exactly the strings Y or N; do not trim, case-convert or coerce booleans/numbers. Missing/null or zero-length input may default to N only for CREATE; whitespace-only and other unsupported text are invalid. Updates require explicit desired and expected Y/N values. |
| Exclusive update difference | Block any other business field edit, segment edit, changed parent, unsafe/duplicate member or metadata/header drift. Require exactly one existing target and matching parent carrier; compare captured package with the baseline audit. |
| Expected-current flag | Require exported current flag to equal expected-current before comparing desired. A mismatch blocks; equal expected/current/desired is a no-op without package. |

## Exclusive update baseline gate

Apply these checks before either the change or no-op decision. The detailed local procedure and acceptance scenarios are in [Bulk Intake](ora_bulk_intake.md#exclusive-flag-update-procedure).

| Check | Required result | If not satisfied |
|---|---|---|
| Input identity | Exact nonblank instance code, no leading/trailing whitespace, at most 30 characters; explicitly resolved KFF/application and target environment | Block; do not normalize to another identity |
| Export identity | ASM_SETUP_CSV_METADATA.xml reports ObjectType=TASK, ObjectShortName=GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES, ProcessType=EXPORT, ProcessStatus=COMPLETED and the exact target ProcessEnv (case-insensitive environment comparison only) | Block wrong-environment, wrong-task, incomplete or template-only evidence |
| ZIP shape | Read the approved archive bytes once. At most 2,000 flat, unique member names; no directory, slash (including ./ prefixes), traversal, absolute, backslash, colon or symbolic-link members; expanded declared total at most 500,000,000 bytes. Only the exact metadata XML and CSV members are accepted | Block unsafe, excessive, duplicate or unsupported input; do not extract it |
| CSV shape | Parse UTF-8 with optional BOM and CSV quoting; unique nonempty headers, consistent row widths and string cell values. Preserve leading zeros, whitespace, case and date/number formats | Block malformed rows/headers; do not repair silently |
| Required members | Exact-case FND_APP_KEY_FLEXFIELD.csv, ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.csv and ASM_SETUP_CSV_METADATA.xml, together with every original CSV member | Block missing members or an empty/header-only baseline that cannot supply the parent/target |
| Exact rows | Exactly one parent with KeyFlexfieldCode/ApplicationId, and exactly one instance with FND_APP_KEY_FLEXFIELD.KeyFlexfieldCode / FND_APP_KEY_FLEXFIELD.ApplicationId / StructureInstanceCode equal to the resolved identity | Block absent or duplicate parent/target, including a target found only under another application |
| Flag evidence | Target header includes ShorthandAliasEnabledFlag; current, expected and desired are canonical Y/N; exported current equals expected | Block missing/invalid/stale evidence before considering a no-op |
| Artifact identity | SHA-256 is calculated from the entire originally captured ZIP bytes, independently of any individual member bytes | Block a mismatched or member-only fingerprint; keep original evidence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COAINS.VALIDATE | step | 2 | validate_input | valid->COAINS.READY | COAINS.COLLECT | stop | Always |
| COAINS.UPDATE_DIFF | step | 11 | validate_input | valid->COAINS.UPDATE_GATE | COAINS.COMPARE | stop | UPDATE_SHORTHAND_FLAG with differing valid current and desired flags |
