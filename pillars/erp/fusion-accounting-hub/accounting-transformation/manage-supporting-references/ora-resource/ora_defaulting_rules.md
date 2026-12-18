# Supporting References Defaulting Rules

Apply defaults only to omitted create fields. Never turn PATCH omission into a
default or clear. Customer, naming and dimension defaults are defined below;
unexposed fields have no REST input default.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| BalancingFlag | false | Create; maintain-balances intent omitted | No | |
| EnabledFlag | true | Create; enabled intent omitted | No | |
| SupportingReferenceTypeCode | C | New customer reference; never change existing ownership | No; conflicting seeded-create intent is unsupported | |
| DimensionFlag | false | New balance-enabled reference; dimension omitted | No; preserve explicit value subject to design rules | |
| DimensionFlag | Omit/null | New no-balances reference | No; explicit non-null input fails design validation | |
| SupportingReferenceDescription | Omit | Create; no description supplied | No | |
| SupportingReferenceName | Requested business purpose, or a readable purpose inferred from supplied code/source meanings; exclude application/event labels and source-system prefixes from generated values | Create when name omitted, including when both name and code are omitted and JERS no-match creation | No; preserve explicit name | resolve_supporting_reference_create_naming |
| SupportingReferenceCode | Uppercase normalized final name, fitted to current limits with space reserved for any collision suffix | Create when code omitted; finish before final required-field validation or loader population | No; advance generated suffixes without asking for a code | resolve_supporting_reference_create_naming |
| SourceOriginCode | Exact returned eligible candidate value, including null | New source/replacement; origin omitted by caller | No; supplied origin must agree with selected candidate | resolve_supporting_reference_source |
| Event/source tuple | Exact selected current-target candidate | New source/replacement | No; verify explicit identifiers agree | resolve_supporting_reference_source |
| SupportingReferenceId and child surrogate | Server/registered loader key resolution | Create or exact existing-row linkage | No; never allocate locally | |
| Unexposed fields | Do not emit YearEndCarryForwardCode, DisplayOrder, EntityCode, AmbContextCode, DimensionValueSetCode, SuppRefOrder or UpdatedInEssbase | Every REST artifact | No; unsupported requested changes block | |

## Create Naming Procedure

This is FSCR create-time policy, not a Fusion server default. Only omitted name
and code fields participate; never generate a description or apply naming to
GET/PATCH/DELETE or an existing source assignment.

1. Preserve explicitly supplied name and code verbatim. Explicit blank, null,
   malformed or over-limit values are validation errors, not omissions to repair.
   Resolve applicable sources and the requested balance mode before deriving
   context; naming cannot invent an application, event class or source assignment.
2. With a supplied name only, derive the code from that name. With a supplied code
   only, infer a readable business-purpose name from its meaningful words and the
   requested purpose, preserving the explicit code. With both omitted, use the
   requested business purpose; otherwise infer a concise purpose from the resolved
   sources' business meanings. Do not concatenate application names, event-class
   labels, technical source identifiers or source-system prefixes into generated
   identity, and do not inherit an application-specific naming pattern. For example,
   a source named `LND Legal Entity` can suggest `Legal Entity`; its `LND` prefix
   does not establish the reference's purpose. Do not strip meaningful business
   words merely because they resemble a prefix. Application/event context selects
   eligible assignments only. With no useful purpose evidence, use `Balancing SR`
   or `Nonbalancing SR` according to the explicit/defaulted balance mode. Do not
   ask solely because naming was omitted; preserve explicit name/code verbatim.
3. Normalize generated codes to uppercase ASCII letters/digits and underscores:
   replace other character runs with `_`, collapse/trim underscores, and use `SR`
   if normalization is empty. Fit generated names to the smaller of 80 and the
   current REST/loader name limits, and codes to the smaller of 30 and the current
   code limits. These are ceilings; smaller verified target limits win.
4. Check names and codes independently through the naming resolver across the
   complete global target, including disabled and seeded definitions and current
   batch reservations. Do not restrict uniqueness to the requested application,
   event class, ownership or balance mode. Test the base, then append ` 2`, ` 3`,
   etc. to generated names and `_2`, `_3`, etc. to generated codes until unused.
   For every candidate, reserve the complete suffix first, shorten only the
   generated stem from the right, and trim trailing separators. Recalculate on
   digit growth and verify final lengths; block if no nonempty stem plus suffix
   fits. Never truncate a supplied field or the numeric suffix.
5. Resolve an omitted name first, then derive an omitted code from its final
   name. Disambiguate only generated fields; a collision in an explicit field
   retains the normal conflict gate. An occupied generated identity remains
   occupied even if its source assignments match; select a new identity for a
   requested create rather than returning a no-op or changing an existing row.
   Failed or incomplete reads cannot prove availability.
6. Reserve each accepted pair in batch input order. When core's live metadata
   confirms parent user-key linkage, copy the final code and actual balance mode
   into that parent's children. Retain explicit/generated provenance, context,
   effective limits, shortening, suffix and absence evidence in the internal
   preflight/preview artifacts. Reconcile those exact final values with core-prepared archive records
   before preview. Generating a name needs no separate confirmation; the normal
   core Data Loader approval still applies.
7. If a generated candidate becomes occupied before submission, cancel and start
   a newly validated core workflow with a fresh candidate and approval. Never edit
   a retained archive or retry a submitted write under a new identity automatically.
   Preserve any server duplicate rejection and reconcile the actual outcome first.

## Create Naming Examples

These synthetic cases describe expected policy; target uniqueness is checked live.

| Input or Existing State | Expected Create Behavior |
|---|---|
| Both omitted; a source application exposes Invoice Date for the requested transaction-date purpose | Derive `Transaction Date` / `TRANSACTION_DATE`, then prove both unused; do not add the application or event-class label |
| Sources from different applications capture the same project-reporting purpose | Derive `Project Name` / `PROJECT_NAME`; additional eligible applications do not change reference identity |
| LND Legal Entity and Project Name are assigned for combined legal-entity/project reporting | Derive a purpose name such as `Legal Entity and Project` with a normalized code; omit the source-system prefix and application/event labels |
| Name supplied; its generated code and `_2` candidate are occupied | Preserve the name; check `_3` and continue until the generated code is unused |
| Code supplied; name omitted | Preserve the code and its explicit duplicate gate; humanize and disambiguate only the generated name |
| Generated code stem has 30 characters and is occupied | Reserve `_2` before shortening the stem to 28 characters; repeat for every suffix, including `_10` |
| Two unnamed creates in one batch have the same context | Reserve the first identity and disambiguate the second; propagate each final code to its own children |
| No useful business-purpose evidence | Use the balance-mode fallback and the same global uniqueness and limit checks |
| Explicit name/code exceeds its live limit or collides | Report the explicit input conflict; never silently truncate, suffix or replace it |
| Global lookup fails or a page is missing | Stop naming with the actual lookup failure; do not claim uniqueness |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SR.APPLY_DEFAULTS | step | 40 | apply_default | applied->SR.VALIDATE_FINAL;blocked->SR.HANDLE_ERROR | SR.CHECK_DEPENDENCIES | stop | Apply documented omitted create values and preserve update omissions |
