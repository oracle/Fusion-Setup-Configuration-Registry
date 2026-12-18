# Supporting References Input Validation

The current REST metadata and registered Data Loader template own transport
shape. This skill defines naming requirements below. Apply only operation-relevant requirements; final required fields follow
documented create defaults.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent and target | Operation, target environment, requested change or browse criteria | Block undefined mutation; allow bounded unfiltered browse | Classify read/create/parent update/source add/origin update/replacement/removal/delete | All | verify_supporting_reference_transport |
| New identity | Optional SupportingReferenceName/business Name, SupportingReferenceCode and requested purpose/source context | Mark omitted name/code pending derivation; do not ask solely for naming | Preserve explicit values; derive only omitted fields through the create naming resolver before final required-field validation, then prove global uniqueness | Create including JERS no-match creation | resolve_supporting_reference_create_naming |
| Existing parent | SupportingReferenceId, exact code or name with all supplied identifiers agreeing | Block exact change | Resolve one current target parent and returned navigation | Exact get/update/delete or source operation | find_supporting_reference |
| Parent deletion readiness | Current DimensionFlag, exact SupportingReferenceCode/SupportingReferenceTypeCode and complete JERS usage evidence | Block an enabled dimension, any matching JERS assignment, or unknown/incomplete evidence | Evaluate current dimension first, then traverse JERS lines through the declared read-only readiness resolver before payload preparation | Whole supporting-reference DELETE only | verify_supporting_reference_delete_readiness |
| Source assignment | Event ApplicationId/EventClassCode and exact SourceApplicationId/SourceCode/SourceTypeCode; nullable SourceOriginCode | Block incomplete final tuple | Resolve application/event labels and the SR-specific eligible source candidate | New source or replacement | resolve_supporting_reference_source |
| Existing source | Exact parent plus ApplicationId/EventClassCode/SourceApplicationId/SourceCode/SourceTypeCode | Block ambiguous change | Retrieve complete affected child scope and exact item | Child PATCH/DELETE/replacement | find_supporting_reference_sources |
| Balance-enabled creation capacity | Current complete target count by ownership and proposed batch count | Block insertion payload preparation until capacity is proved | Run verify_supporting_reference_capacity; report any 5 seeded + 25 customer / 30 total breach upfront with existing, requested, projected and available counts | New balance-enabled definitions, before payload creation | verify_supporting_reference_capacity |
| Final archive records | Current core-generated root/child template, key mappings, requested operation and final archive records | Block mutation preparation if contract or captured evidence is missing, not because approval is pending | Use core's metadata/sample and active-session validation workflow; the final retained archive and matching digest are required before Task Hook preview | Mutation/sample | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Business aliases | Map Name to SupportingReferenceName and Description to SupportingReferenceDescription; reject conflicting alias/canonical values | Input normalization | |
| Code | Require [A-Z0-9_]{1,30}; reject invalid explicit code without silently rewriting | Create final state | |
| Generated identity | Derive omitted fields before requiring final code/name; preserve explicit blank/null/invalid values as validation errors. Check generated name <=80 and code <=30, or smaller live REST/loader limits, after suffixing and in prepared archive records | Create final state | resolve_supporting_reference_create_naming |
| Text lengths | SupportingReferenceName <=80; SupportingReferenceDescription <=240; EventClassCode and SourceCode <=30; SupportingReferenceTypeCode and SourceTypeCode <=1. Apply any smaller current target limits | Supplied/final values | verify_supporting_reference_transport |
| Booleans | Accept clear Boolean business intent; normalize BalancingFlag, EnabledFlag and DimensionFlag to JSON true/false. Distinguish omitted, null, false and blank; never send Y/N strings as REST booleans | Supplied/final flags | |
| IDs | Preserve server identifiers as text; never round BigInt values, invent IDs, or derive child URL keys from concatenation | All identity fields | |
| Parent required fields | Require final code/name; default enabled and balance flags only under declared rules. Required server-generated ID is not a user-input requirement for POST | Create | |
| Parent mutability | Code, BalancingFlag and SupportingReferenceTypeCode are create-only. SupportingReferenceId is read-only. Reject changes before preview | Parent PATCH | verify_supporting_reference_transport |
| Child mutability | ApplicationId, EventClassCode, SourceApplicationId, SourceCode and SourceTypeCode are create-only. PATCH changes SourceOriginCode only; a changed source tuple is explicit DELETE plus POST | Child changes | verify_supporting_reference_transport |
| Hidden fields | Reject EntityCode, AmbContextCode, YearEndCarryForwardCode, DisplayOrder, DimensionValueSetCode, UpdatedInEssbase, SuppRefOrder, audit/version fields and unexposed translation fields as REST business inputs | Artifact preparation | verify_supporting_reference_transport |
| Loader-only fields | Parent linkage, RestAction and customSupRefSourceAssignment may appear only as registered loader metadata/columns. Never include them in a child REST body or fabricate surrogate values | Artifact preparation | |
| Source origin | Preserve the exact selected candidate's origin including verified null. Do not use an unconditional blank-origin default or guess an absent candidate field | Source add/replacement/origin change | resolve_supporting_reference_source |
| Omission and clear | Omitted PATCH fields preserve current state; explicit null/blank clears only a mutable nullable field with supported loader encoding and explicit intent | PATCH | |
| Archive-record reconciliation | Reject duplicate/conflicting parent or child operations, wrong component, extra/missing rows, unknown keys, lossy flags and wrong parent linkage; compare the final archive records against semantic intent | Before preview | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SR.VALIDATE_INPUT | step | 10 | validate_input | valid->SR.RESOLVE_REFERENCES;invalid->SR.HANDLE_ERROR | none | stop | Validate supplied input; defer documented defaultable fields |
| SR.VALIDATE_FINAL | step | 50 | validate_input | valid->SR.ENFORCE_DESIGN;invalid->SR.HANDLE_ERROR | SR.APPLY_DEFAULTS | stop | Validate resolved/defaulted final state and core-prepared archive values before preview |
