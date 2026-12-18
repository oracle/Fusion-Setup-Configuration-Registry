# Native Dunning operation contracts

Read this reference when a request involves invoice attachments, a context change on a plan with existing details, or physical Delete. It distinguishes a confirmed native interface from an operation implemented by this task's CSV adapter. The adapter's lifecycle remains Create/Update; native interface documentation does not extend its operation or field allowlists.

## Invoice-copy delivery

The native Send Dunning BI Publisher model has an invoice-attachment query. It selects existing printed transaction-copy documents, associates them with Dunning transactions and payment schedules, and supplies document-version identifiers as attachments. Its selection includes the `PRINTED_TRX_COPY` category and uses `attachment_rank <= SEND_DUNNING_TRX_THRESHOLD` from the set-0 setup questionnaire. The dedicated threshold setup view binds that question, and its entity validator rejects negative values. The shipped seed is 0; never assume that is the selected environment's current value or apply it as a task default. Rank ties mean the predicate is not a strict attachment row-count limit.

The inspected attachment query does not read the plan's `IncludeTrxCopy`. Do not report that native invoice delivery is absent merely because the plan flag is not consumed by the previously inspected process parameters. Equally, do not promise attachment delivery from a plan-flag update or invent a Y/Boolean code mapping.

For an invoice-delivery request, identify the intended result and retain the distinction between plan configuration and correspondence processing. The owning setup workflow must establish the current threshold; the owning invoice/document workflow must establish the printed copies. This task neither changes those prerequisites implicitly nor executes correspondence. Creating a plan does not create invoice documents. A later delivery claim requires actual generated attachments and the appropriate downstream evidence.

Plan-field preparation preserves supplied native strings verbatim within 10 characters. Explicit null/blank is a blank CSV cell; omitted Create stays blank and omitted Update preserves the existing value. No default N, label mapping or business enum is inferred. The exact immutable notice and full-aggregate reconciliation remain required. This resolves the requested input/defaulting parity; it does not certify native clearing, business-code effects or invoice delivery.

Evidence: DUN-NATIVE-FB359CD578, DUN-NATIVE-41C7C69796, DUN-NATIVE-72682DC21C and DUN-NATIVE-EA2524B85C.

## Explicit edits to existing details

Use the nested FSM detail Update operation for an existing row. Match every portable-key component from the baseline: parent plan Name, StageNumber, BucketName, SetCode and BucketSequenceNum, applying only the established source-backed numeric/projection comparisons. Never use the visible table position as identity or create a replacement row when the exact target is missing.

The supported editable values are TemplateName, XdoTemplateId, WaitDays, CallbackFlag and CallbackDays. TemplateName/XdoTemplateId must be an independently observed pair; do not derive an ID from a label. Preserve omitted values. A callback change still requires the complete explicit flag/days pair: Y/7 or N/blank needs no uncertainty receipt; other pairs retain the existing exact acceptance and readback requirements. No callback default is inserted.

The UI binds these values to loaded detail rows and commits through native validation. The CSV path matches incoming references to the existing alternate key and updates that same row through the trusted native reader. This identity-preserving field edit does not require a new migration service. Preserve the parent, other details, translations, other plans and metadata. Validate the exact candidate, compare all selected aggregate rows, and propose a reverse update only against matching current state. Native persistence remains separately qualified.

Reverse preparation must also pass the existing reference checks. For example, restoring an earlier template pair still needs the applicable independently observed mapping; this contract does not promise unrestricted automatic undo after every template change.

This contract covers the explicitly selected scope of editing existing detail values while preserving identity. The UI's ability to select a different aging-bucket line is not mapped into this scope when it would change the import key. Changing StageNumber, parent/context keys, adding/removing rows or converting methodology is not an implicit side effect of an ordinary detail edit.

Evidence: DUN-NATIVE-24FD8FE7DB (UI controls), DUN-NATIVE-D908F3E44F (detail setters), DUN-NATIVE-3A6044984F (detail alternate key/validation) and DUN-NATIVE-AA9A655409 (nested import matching/reader).

## Root Update and existing-detail context migration

The native service declares `updateDunningPlan(dunningPlan)` using the `DunningPlan` service type. Its advertised identity is `DunningPlanId, AgingBucketId1, SetId1`. The inspected type exposes scalar plan fields and contains no detail or translation collection. This is a root Update contract, not a complete aggregate-migration contract or permission to supply those native identifiers as CSV columns.

The separate FSM nested import resolves incoming references and matches details by `StageNumber, DunningPlanId, AgingBucketLineId`. Parent/detail and translation relationships also involve SetId. Changing a bucket or methodology can alter the incoming detail's matching identity; a cascade-update declaration does not establish replacement, superseded-row removal, translation-set handling or recovery.

Preserve ordinary supported updates and the existing no-detail context-update path. For a context change with existing details, report the missing old-to-new matching, retention/removal, translation and recovery contract. Do not silently recreate children, treat omitted rows as removal, or relax the current migration guard because the native root service exposes Update. A broader operation needs an established governed aggregate route before this adapter can map it.

Evidence: DUN-NATIVE-116BAF9FAF, DUN-NATIVE-84199E14D1, DUN-NATIVE-3A6044984F, DUN-NATIVE-AA9A655409, DUN-NATIVE-50ABB6FC40 and DUN-NATIVE-60DDEBEE8F.

## Native Delete

The native service declares `deleteDunningPlan(dunningPlan)` using the same `DunningPlan` type and advertised identity. Native UI removal exists and includes a seeded-application-record guard. The UI guard is not proof of identical service-side enforcement. Schema optionality alone does not determine which identities, privileges or eligibility conditions a deployed delete operation requires.

This confirms native Delete capability. It does not establish a task CSV deletion directive, automatic detail/translation cleanup or a governed execution path for this skill. Native service identity fields absent from the task CSV require a supported identity-resolution mechanism; never derive numeric IDs from names or reuse stale identifiers.

Keep Delete outside the adapter's lifecycle allowlist until the owning governed loader/service route defines identity resolution, seeded/usage eligibility, child and translation outcomes, recovery limits, and exact-candidate approval. Do not add an ad hoc service write, fabricate a CSV action column, or substitute disabling/end-dating for physical Delete. No native operation described here is executed by this reference.

Evidence: DUN-NATIVE-116BAF9FAF, DUN-NATIVE-84199E14D1 and DUN-NATIVE-3D5533EFD6.

## Evidence boundary

These contracts are based on retained native source and schema evidence. Source IDs identify authoring provenance, not files required on a customer's machine. Deployment/release parity, selected target values, native persistence, cleanup and delivery remain independently verified outcomes. Trusted Fusion helper libraries need not be copied or privately reimplemented to use the established contracts.
