# Native FSM contract

## Identity and immutable native sources

Task PJF_MANAGE_REVENUE_CATEGORIES uses Application Standard Lookup
FND_APP_STANDARD_LOOKUP. Task scope is edit of the fixed
PJF_REVENUE_CATEGORY, with ViewApplicationId 0 and SetId 0.

Require exactly these original ZIP members, with original case and header order:

```text
FND_APP_STANDARD_LOOKUP.csv
ORA_FND_APP_STANDARD_LOOKUP_CODE.csv
ASM_SETUP_CSV_METADATA.xml
```

Parent header:

```csv
LookupType,Meaning,Description,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,ModuleId,CustomizationLevel,RestAccessSecured,BossAppPackageName,BossAppPackageVersion,BossModuleName,BossIdentifier
```

Child header:

```csv
FND_APP_STANDARD_LOOKUP.LookupType,LookupCode,Meaning,Description,EnabledFlag,StartDateActive,EndDateActive,DisplaySequence,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,Tag
```

There is no operation, language or DFF column. Native upsert cannot distinguish
business CREATE from UPDATE; task reconciliation must do so before packaging.
Keep original selected-schema metadata bytes, including hierarchy, selected scope,
column types/order and any sentinel IDs. Never replace a metadata sentinel with
a real export ProcessId or fabricate metadata from these example headers.
Require compatible actual target/schema-source/baseline release. Select schema
source before acquisition: normal baseline-schema mode uses the successful populated
baseline itself, including its original metadata; an explicitly selected template
mode also requires a successful separate template. Use the Native schema-source
acquisition table in ora_reference_lookups.md, including existing async download
reuse and Async evidence disposition. Unknown outer status alone is not a failure;
unresolved or contradictory process evidence, release mismatch or schema drift
blocks even when XML says completed.
An unused template is not a required source; retain any earlier failed attempt as
historical evidence without promoting its status. Never reuse manual UI comparison
exports as preparation sources.

## Codex preparation directives

These are task-specific business-to-native mappings, implemented by
scripts/evaluate_revenue_categories.py prepare/evaluate. Use that task-local
implementation under references/task-hook-evaluation.md; do not replace it with
ad hoc transformation or authored passing results. They grant no external
execution or approval. Use the owning workflow's supported file interfaces;
never import framework Python functions or reproduce its loader implementation.

1. Resolve regular-file source paths and active project output paths canonically.
   Reject traversal, absolute/member paths, duplicates, symlink members/outputs,
   encrypted/corrupt or unbounded archives. Inspect without executing content;
   enforce bounded size/member count under the owning validator. No unsafe
   extraction, overwrite or output under project/_template. Keep sources immutable.
2. Require genuine successful exact-task populated export evidence for the
   selected target/profile. Use baseline-schema mode normally; use a separate
   header-only template only when explicitly selected and independently acquired
   successfully. Inspect existing async downloads first; apply the owning
   acquisition/evidence rules without inventing success or resubmitting. Retain
   schema_source kind (baseline or template), original ZIP hash, native release
   and ASM hash; template-only fields are null in baseline mode. Bind required
   source hashes and the complete business snapshot to the same run. Header-only export cannot supply a parent or existing
   update fields. Export omissions cannot establish absence or seeded provenance.
3. Validate exact members/headers, sole parent identity and parent controls;
   reconcile every baseline child with complete current state, including seeded
   rows, using the owning Audit reconciliation rule: compare business fields,
   identity and parent controls; retain audit-only differences separately. Do not
   equate migration markers with usernames or require their literal equality.
   A requested update must exist exactly once in both native baseline and
   current state and pass authoritative provenance protection. Stop on business
   drift or incomplete scope; unrelated audit-only differences do not block create.
4. Copy the entire parent CSV byte-for-byte from the populated baseline. Copy
   ASM_SETUP_CSV_METADATA.xml byte-for-byte from the compatible selected schema
   source (the same baseline in baseline mode; original template in template mode).
   Do not edit parent/audit/security/module or type-level fields.
5. For each new absent code, emit fixed parent join, exact LookupCode and Meaning,
   explicit validated values and disclosed EnabledFlag Y when absent. Optional
   absent fields and audit are empty new-child cells. A supplied Tag maps exactly
   to the existing Tag column; an omitted Tag produces an empty new-child cell.
   Map ISO dates to native
   YYYY/MM/DD, EnabledFlag to Y/N and signed integers to exact decimal text.
   Do not invent seed/current dates, sequence, description, Tag or audit values.
6. For each changed existing customer row, start from its complete native baseline
   row. Replace only explicitly supplied supported non-key fields. Omitted cells,
   including an omitted Tag and Description/dates/sequence/EnabledFlag/audit, remain exactly as
   decoded in that row. An explicitly supplied Tag replaces only that customer
   row's Tag cell; do not append, merge, split or reinterpret its content.
   Do not serialize sparse business input directly to CSV.
   Evaluate the merged date pair after applying replacements and explicit clears.
   For clear_fields, set only the five allowed optional columns to an empty cell
   under the Native optional-field clear contract below. No omitted business
   field becomes a clear; null/empty/whitespace without the directive blocks.
7. Output only changed requested children, in stable request order, with the
   original child header. Exclude no-ops and all unrequested children. Use correct
   CSV quoting and native encoding; never strip embedded text or use string joins.
   Validate whole batch before any output. If all rows match, create no ZIP.
8. Validate the resulting original ZIP and business/source mapping before Loader.
   Record hashes, task/target binding, per-code actions, defaults, preservation
   checks and errors in the untracked project workspace. Never persist credentials
   or expose internal Loader envelopes in business reports. Retain protected
   owner-required preflight and approval artifacts under their owning contracts.
   A mapping receipt is not proof of origin or approval.
9. Complete normal Loader preflight on the exact immutable final ZIP before
   Task Hook data-load. Evaluate that retained artifact and its hash-bound
   original-source mapping through the returned rule plan, then use the public
   Task Hook preview, approval and archive-verification commands. Never invent
   a passing result, add columns, edit the final ZIP or manufacture an envelope.
   Submit the unchanged verified envelope with the retained approved preflight.
   After approval do not reopen original sources, rebuild, refresh business
   lookups or rerun rules; changed artifact/context requires fresh validation
   and approval through the owner.

## Native optional-field clear contract

Explicit customer update clear_fields may name Description, Tag, StartDateActive,
EndDateActive and DisplaySequence. Each maps to an empty cell in its existing
native child column, starting from the complete reconciled baseline row. All
other cells, the parent and original ASM remain unchanged. Do not use a guessed
sentinel or a different importer. Integer zero is a value, never a clear.

The source-derived authority is the task-native Application Standard Lookup
(LookupWS) CSV/XML chain, also documented in Project Priority Values' Native
customer-code clear contract: the task migration helper selects setupHub
XmlCSVAMImpl and CSVXmlTransform, which enables explicit XML null output on root
and accessor view objects. This task uses the same standard lookup child shape;
its exact native member, column/type, scope and source-release checks still apply.
This is source-based mapping support, not a claim of a fresh Revenue Categories
live clear test. After terminal import, independently verify every requested
clear is empty and every omission, unrelated row and parent control is preserved.
A successful preparation or import receipt alone does not establish a saved clear.
An already-empty clear is a no-op, with no ZIP if no other delta remains.

## Interpretation and consumer limits

The model has Meaning capacity 80, Description 240, LookupCode 30 and integral
DisplaySequence precision 18. The authored request policy now follows Source
Applications: supplied negative or fractional sequences require corrected input;
zero remains accepted. That policy is owned by input validation/design enforcement,
not a claim that the native model prohibits negative integers. Preserve any
omitted existing sequence, including a negative value.
Start <= End is inclusive when both dates exist.
Model defaults do not authorize changing omitted existing fields. Extensible
lookup configuration does not make every seeded row editable. The skill protects
all seeded/unknown-provenance rows even where the model permits some text edits.

Consumer availability is separate from save success. For the expenditure
consumer, no end date allows a value regardless of its start date; otherwise
today must fall inclusively between both dates. That consumer does not filter
on EnabledFlag. End-null and start-null cases therefore differ; do not replace
this behavior with a universal active predicate.
The event-type consumer also needs separate deployed qualification. Planning
resource type 14 is not a category code. Lookup creation does not set accounting
maps, refresh sessions, rerun revenue or verify downstream consumers.

## Tag contract

Tag is an optional string with a maximum length of 150 characters. Oracle's
26D Standard Lookup Codes create/update contract exposes it as writable.
General lookup guidance describes user-defined tags and does not validate their
descriptions; some products assign additional meaning. This skill does not
infer a project-specific Tag vocabulary or apply legislation-code syntax from
a different lookup consumer. Preserve exact characters, including punctuation,
case and signs, and use the existing native CSV quoting rules. Do not convert
Tag to an array or manufacture a tag from the category code or label.

Tag is supported on customer create and explicit customer update. The owning
input-validation resource defines its type/length; design enforcement owns
clear/provenance/scope decisions. An omitted update Tag is preserved. No-op and
conflict comparisons include Tag when supplied. After import, independently
read back a supplied Tag exactly and verify every omitted field. Supported
create/update requests use the native-contract compatibility gate without
a separate qualification or SME-evidence prerequisite.

## Public references and release boundary

Latest available public documentation entry points resolved to 26D when checked
20 November 2026. The initial native source reports 11.13.27.01.0; require a successful
compatible acquisition for every required source before use. A changed native contract blocks
until its mapping is reviewed; the supported contract does not require a new
qualification record or SME acceptance for each request.

- [Lookup Tag purpose](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/what-s-a-lookup-tag-used-for.html)
- [Writable lookup-code fields, including Tag](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-lookupcode-patch.html)
- [Standard lookup codes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-standard-lookups-lookup-codes-adf.html)
- [Lookup configuration](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-lookups.html)
- [Create event types](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/create-event-types.html)
- [FSM CSV packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

Do not infer native parser or commit behavior from UI behavior. Native label
conflict results, translation propagation and partial-commit boundaries remain
evidence limits, not extra prerequisites for a supported category save. Retain
whole-batch preflight, exact readback and reconciliation without blind replay;
do not promise atomicity.
Native translations are excluded; changing a source label may affect linked
translations and must be disclosed rather than promised absent.
