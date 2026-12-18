# Fast Formula Dependency and Resume Contract

Use this contract only when Absence Types, Absence Plans or Leave Agreements
selects, changes or explicitly revalidates a formula attachment. An unrelated
update, a plain View/History request or an unchanged formula does not trigger
formula creation or require the requester to re-enter a formula.

## Ownership and applicability

The owner is [Payroll Fast Formulas](../../../global-payroll/payroll-tools/fast-formulas/SKILL.md),
`hcm.global-payroll.payroll-tools.fast-formulas`. Delegate identity, type,
effective scope, compilation-state and requested source-content checks to its
declared resolvers. The absence consumer still owns attachment-point eligibility,
controllers, current selectable LOV membership and the final attachment ID.
A manifest dependency alone does not perform this handoff.

| Consumer | Attachment-point evidence to retain |
|---|---|
| Absence Types | Conversion uses `AbsDurFormulaId` / Global Absence Type Duration; Validation uses `AbsValFormulaId` / Global Absence Entry Validation. Verify each attribute and its selection binding against the current target contract and registered template before preparing it. Other formula fields, including exclusion or rule formulas, require their own confirmed type, component, operation and current selection binding; do not reuse either mapping by name similarity. |
| Absence Plans | Retain every exact parent/child binding in the task's Lookup Execution Rules and Additional Formula Attachment-Point Bindings. Component plus attribute is the identity: parent AccrualFormulaId and accrualBands.AccrualFormulaId are different attachment points. Preserve plan-type, rate-rule, LDG and effective-date gates. |
| Leave Agreements | Retain the existing Validation, conditional Eligibility and per-child Payment Percentage Display Formula resolvers. Preserve Formula/Profile exclusivity, child-specific Override Allowed and current-version Edit semantics; do not add dated operations. |

Certifications' Managed by entitlement formula trigger is not evidence of an
attachable formula identifier. Categories, Reasons and Certifications acquire
no formula dependency from this contract.

## Resolve the conditional dependency

1. Identify the exact affected component/attribute, user-selected formula or
   explicit creation intent, business purpose, expected formula type, selected
   environment, LDG/global scope and applicable effective coverage. Preserve
   existing operation-specific date rules. Missing identity or type evidence
   requires a focused selection or a reported attachment-contract gap.
2. Use the owner's `describe_fast_formulas_resource`,
   `resolve_fast_formula_action_target` and
   `resolve_fast_formula_type_reference` contracts as applicable. Require one
   exact persisted formula matching the consumer's type, environment, scope and
   required effective coverage. Never copy Recruiting's Global scope default
   into Absences or add unsupported filters to an attachment LOV.
3. Require owner evidence of compiled-valid state (`Compiled=Y` and
   `CompileStatus=V` when those values are established by the current contract).
   An ID, name-only match, source file, accepted load or submitted compile job
   alone is not readiness. Retrieve source through the owner's declared content
   action only when requested or needed to assess supplied business logic;
   follow its called-formula checks when applicable.
4. After owner verification, run the consumer's existing attachment resolver.
   For Types, use `resolve_absence_type_formula_attachment` and its explicit
   component/field/type bindings. Require fresh consumer metadata to map
   FormulaId to the selected field, the current registered loader column, and
   a confirmed current selection-service finder before matching the owner's ID.
   A missing `lov.childRef` alone is not a missing binding when that declared
   resolver and metadata establish it; a conflicting or absent ID mapping or
   unsupported selection-service contract remains a blocker. Never guess a
   lookup from a field name or apply an unbound formula type.
   Plans and Agreements keep their existing exact type-specific, fully paged
   LOV resolvers. Require the same FormulaId; keep names as review evidence and
   serialize only the ID into the exact supported field.

| Dependency outcome | Action |
|---|---|
| not_required | Continue the original task with no formula handoff. |
| resolved | Continue to the existing consumer reference/validation nodes. |
| missing | A successful complete lookup found no exact compatible formula and creation was not requested: preserve scope/evidence and offer the owning workflow. Do not claim tenant-wide nonexistence. |
| uncompiled | A persisted formula is not compiled-valid and owner work was not requested: offer owner diagnosis/compilation. Do not attach or submit another compile job. |
| owner_work_requested | A successful complete lookup found a missing formula and the user explicitly requested create-if-missing, or a persisted formula needs explicitly requested compilation. Return FORMULA_CREATE_AND_RESUME with the preserved request and confirmed owner-work intent. Continue the owner handoff without asking the user to repeat the request. This is authorization to prepare the work, not approval to load or compile. |
| ambiguous | Ask for the distinguishing formula/type/scope; do not choose the first result. |
| incompatible | Explain type, scope, effective coverage or attachment incompatibility; request a compatible choice or explicitly requested owner work. |
| lookup_failed | Retain the actual auth, transport or API failure; never turn it into missing or automatically create a substitute. |

## Owner handoff and return

The Absence skill owns completion of the user's compound request. Its terminal
returns control to orchestration; it does not itself perform a formula write.
Use FORMULA_HANDOFF_REQUIRED only when owner work still needs to be requested.
When the user already requested it, return FORMULA_CREATE_AND_RESUME and continue
the existing Payroll Fast Formulas workflow in the same compound request. Do
not end with another recovery offer or require a separate "continue" message.
Payroll files and execution services remain unchanged; Absences supplies the
handoff, gathers missing business inputs and manages the return to its consumer.

### Requested create, save, compile and attach

1. Before handoff, preserve the complete consumer request, including every
   parent/child formula attachment. Ask only for missing formula business
   inputs: exact name, purpose or rule/source, required outputs/error message,
   intended scope and effective coverage. Carry the attachment's expected
   formula type, known LDG, environment, dates and supplied logic forward; do
   not ask for them again. Let the owner resolve technical IDs and its documented
   FormulaCode default. Do not ask for source-system keys. Never choose global
   scope merely because a consumer's LDG is absent.
2. Invoke the existing owner skill with explicit create-if-missing intent. The
   owner rechecks exact identity/type/scope/coverage, validates the type-specific
   inputs and outputs, and prepares its supported FastFormula HDL source with
   the separate ClobFiles member. A failed or incomplete lookup, ambiguity or
   incompatible existing formula is not absence and never permits a substitute
   create or overwrite. Reuse a compatible persisted formula instead of loading
   it again; a pending/uncertain previous attempt requires reconciliation.
3. Obtain the owner's exact creation preview and the core.data-loader session
   approval, then use that same session to save through its declared workflow.
   Verify terminal load success and one persisted identity, type, scope, dates
   and saved source. An accepted load alone is not saved-formula verification.
4. For the persisted formula, obtain separate approval for the owner's exact
   submitCompileJob request, resolve its FormulaId and effectiveDate, submit
   once through the owner's declared shared client, and monitor through its
   declared primary lookup. Preserve job IDs and compiler messages. Stop on a
   failed/uncertain job or the owner's timeout; reconcile before any new job.
   Never compile again merely because the consumer invocation resumed.
5. Require verified owner completion: exact persisted identity, requested type,
   scope and effective coverage, saved-source evidence when authored, and
   compiled-valid state. Record completion per attachment. For several formulas,
   retain completed work while the next requested dependency is processed; do
   not replay successful loads or jobs. The consumer cannot be submitted with
   a remaining missing, failed or uncompiled requested dependency.
6. Automatically start a fresh invocation of the original consumer at its
   registry start_node, as already requested by the compound create-and-attach
   task. Recheck Redwood and current consumer bindings/LOV membership, including
   child row identity and formula/profile controllers. Attach only the verified
   FormulaId at the original component/attribute. If consumer selectability
   fails, preserve the completed formula and report an attachment blocker;
   do not return to formula creation or remove the requested attachment.
7. Prepare and present the complete consumer source and its own immutable
   core.data-loader preview. Obtain the separate consumer approval, execute
   once, and verify the saved type/plan/agreement and every requested formula
   attachment. Report partial completion until this final readback succeeds.

The owner must confirm its supported execution contract. If a required owner
step is unsupported, preserve the absence draft and report that specific gap;
do not replace it with a browser, consumer-local formula write or new loader.

Persist `formula_dependency_resolution` and `formula_dependency_handoff` inside
the consumer's existing configuration blueprint and skill-run artifacts. Retain
normalized request, request fingerprint, selected formula identity/type/scope,
attachment component/field, environment, operation/date, original failure and
owner evidence references, confirmed business choices, pending actions and the
consumer's actual registry start_node as the resume entrypoint. Bind evidence
to formula identity and source/schema fingerprints when source was inspected.
Persist explicit creation/compilation intent separately from approvals,
`resume_requested`, the missing-input list, and per-attachment stages
(`input_required`, `owner_preparation`, `load_approval_required`, `load_pending`,
`saved_verified`, `compile_approval_required`, `compile_pending`, `owner_verified`,
`consumer_revalidation`, `consumer_approval_required`, `attachment_verified`,
or `blocked`). Keep safe evidence and external job references; never persist
credentials or treat stored approval references as reusable execution tokens.

After verified owner completion, honor the original create-and-attach request
as the continuation instruction; do not ask for confirmation to return control
to the same absence skill on a fresh invocation at its declared start_node.
Recheck its Redwood prerequisite; refresh changed formula evidence and rerun
consumer attachment lookups and dependent validation. Preserve unchanged intent
and confirmed choices. Changed formula identity, content, scope, effective
coverage or consumer controllers invalidate affected evidence and previews.
Never jump directly to an old checkpoint or reuse the prior consumer approval.
An accepted/uncertain formula or absence load must be reconciled through its
owner before preparing any replacement or resubmission.

Formula creation/change/compilation retains the owner's approval. The absence
attachment retains the consumer's core.data-loader immutable preview and approval.
Creation, compilation and the consumer load each retain their required exact
preview and approval; approval of one never approves the next. Do not package
FastFormula rows in an absence archive, reuse either approval for
the other operation, add a second loader or automatically delete/replay a
successful prerequisite when the consumer fails. Record partial completion.

## Documentation and evidence

The 26D Fast Formula readiness topic confirms the current formula lifecycle and
seeded-formula restriction. Current unversioned Oracle formula guides provide
the attachment types below; verify target metadata rather than treating guide
titles as exact LOV names. Development acceptance exercised the complete US
Generic type flow: separately approved formula creation and compilation, fresh
consumer resumption, and verified creation with the newly compiled formula
attached. Plans and Leave Agreements have offline route/contract coverage;
their live attachment flows were not exercised for this change.

- [26D Fast Formula experience](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/payr-26d/26D-payroll-wn-f50996.htm)
- [Formulas for Absence Types](https://docs.oracle.com/en/cloud/saas/human-resources/oapff/formulas-for-absence-type.html)
- [Formulas for Accrual Plans](https://docs.oracle.com/en/cloud/saas/human-resources/oapff/formulas-for-accrual-plans.html)
