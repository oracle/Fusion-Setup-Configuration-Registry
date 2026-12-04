# Adapter source review

Primary CodeSearch evidence is now captured. Create and update business-code fields
are bounded to the existing EXM_SIC_CODE lookup type. Parent/translation entities
remain preservation surfaces. Keys and audit fields cannot be updated.

LookupGenericEO proves the default EnabledFlag=Y and ChangeSinceLastRefresh=N,
required Meaning, date ordering, and code/meaning uniqueness within type/view/set.
The SetCode resolver maps exact code to SetId; missing values may produce skipped
rows and warnings. An empty export is not absence proof.

The local Builder correction qualifies explicit hash-bound template/current roles
for genuine empty current exports. The completed resource registry and adapter
validate source keys and field contracts; destination reads qualify type/view/set
identity and absence independently. Generated and task-specific suites and final
noship packaging passed. Native automated audit passed; developer semantic
review and live import/persisted-state qualification remain separate project gates.

## Runtime ownership

The runtime is a SIC-specific transformation and verification adapter. The four
CSV members and their source-reviewed schema are fixed; callers cannot substitute
a different task, add editable fields, change keys, or enable metadata-driven
extension policies. Only FUN_APP_GENERIC_LOOKUP rows for EXM_SIC_CODE may be
created or updated. Type and translation members are preservation evidence.

Generic descriptor interpretation was removed: nullable-key policies, arbitrary
typed fields, derived-date aliases, transient-field rules, configurable node
sequencing, conditional resolvers, and evidence overrides have no execution path.
The local ZIP/CSV operations serialize this one task's artifact; they provide no
extensible package service. Export processes, network reads, import execution,
retry policy and approval remain with the existing shared/core workflows.

Tests use synthetic SIC packages, reject another task and altered schema, reject
companion-entity authoring, preserve unrelated rows, and verify the supported
create/update, date, provenance, timeout and failure-reporting behavior. No live
qualification is implied by those offline results.
