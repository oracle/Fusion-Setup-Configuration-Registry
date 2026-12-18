# Exact-task FSM package contract

Task: IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS. Object: FUN_APP_GENERIC_LOOKUP.
The current target evidence is CPTEEHGQY release 11.13.27.04.0. This is evidence
scope, not a release compatibility promise. Revalidate each selected target.

The native package has ASM_SETUP_CSV_METADATA.xml and four exact CSV members:
ORA_FINANCIALS_GENERIC_LOOKUP_TYPE.csv,
ORA_FINANCIALS_GENERIC_LOOKUP_TYPE_TRANSLATION.csv,
FUN_APP_GENERIC_LOOKUP.csv and FUN_APP_GENERIC_LOOKUP_TRANSLATION.csv.
Derive exact headers/order/types, XML paths/file grouping and transport markers
from a fresh same-task template/current package. Never hand-invent a header or
require export-local node sequence numbers to equal an unrelated capture.

The functional descriptor e2e-adapter.json records the evidence-backed field
and identity contract. Only FUN_APP_GENERIC_LOOKUP code create/update operations
are implementor targets. Natural key: LookupType, LookupCode,
ViewApplicationId, SetCode. Require explicit Meaning and EnabledFlag for create.
Only Meaning, Description, EnabledFlag, StartDateActive, EndDateActive,
DisplaySequence and Tag may be requested, subject to customization, predefined
and consumer-specific rules. Dates use strict ISO business input and documented
export-date parsing. Omitted updates preserve the fresh complete row. Explicit
clears, parent/type edits, identity changes, translations, DFF and audit inputs
remain unsupported. Audit columns receive only source-evidenced transport handling.

Source: appsLookupServiceAMImpl.java, financialCommon/fun/appsLookups/
appsLookupsService/applicationModule, indexed FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64.
Lines381-382 filter exported types to those with a non-seed-updated code. Parent
XML is conditionally imported at438-461; code XML has an independent branch at
463-546. Thus an existing seeded parent may be omitted without proving absence.
For source-qualified code-only preparation leave type and translation CSV rows
empty; never synthesize/import a parent. Verify the existing parent independently.
Target CSV-to-XML acceptance remains a controlled live qualification requirement.
When updating an existing code its exact fresh exported row is mandatory; no
manufactured before-values or matching/upsert shortcut is allowed.

Lines476-532 resolve SetCode and remove unresolved set rows with warnings.
Therefore resolve COMMON or another explicit set on the target and require zero
failed/skipped rows and unresolved warnings. Parent/code commits are separate
(457-459,542-544); atomic preflight does not establish transactional rollback.
Preserve seeded lifecycle statuses and unrelated rows. A task export excludes
some seed data and is not a global absence or preservation proof; supplement
current parent/set/seeded-consumer observations and disclose coverage limits.

Current source access and export observations are evidence, not proof of live
write privileges, all product semantics or successful execution. Unknown field,
blank/default, application-validation, package or consumer behavior blocks that
operation until authoritative evidence or a controlled approved test resolves it.

For Extensible parents, Tag writes are blocked. Lifecycle/scalar updates beyond
Meaning/Description require explicit non-predefined evidence. This FSM route
additionally blocks maintenance of seeded/unknown-provenance Extensible values;
it does not assert that Oracle globally forbids all such text changes.

Create-only transport initialization: the generator explicitly serializes ChangeSinceLastRefresh=N from the required LookupGenericEO entity default (SRC-CASE-CODE-EO, lines 350-363), following the delivered Corporate Card Expense Types pattern. A blank flag is rejected during independent candidate validation. The flag is not a business input, update field or permission to write translations.
