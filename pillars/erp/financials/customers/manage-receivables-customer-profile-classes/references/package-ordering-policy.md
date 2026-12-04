# Package ordering validation policy

## Validation contract

This task uses the `export-local` NodeSequence policy. The adapter validates each package's own sequence values while requiring an exact task identity, member inventory, object name, CSV header order, scalar types and XML node path. Every expected object must have exactly one metadata contract. Each sequence must be a positive integer in canonical decimal form. A duplicate sequence within the same declared XML file and hierarchy level is rejected.

Sequence values may differ between separate exports without changing those schema identities. A candidate preserves the current-data baseline's metadata bytes; it must not substitute template metadata or rewrite metadata to force compatibility. Source IDs: `SRC-CODE-XMLCSV-V2`, `SRC-PACKAGE-TEMPLATE`, `SRC-PACKAGE-CURRENT`.

## Hierarchy identity

The descriptor binds `AR_CUSTOMER_PROFILE_CLASS` and `AR_CUSTOMER_PROFILE_CLASS_AMT` to `AR_CUSTOMER_PROFILE_CLASS.xml`. Their distinct XML path levels define their parent/child relationship. The amount row also requires the exact portable parent Name. Sequence order does not replace that identity check or permit reparenting. Source IDs: `SRC-CODE-MIGRATOR`, `SRC-CODE-PROFILE-CLASS-AMOUNT-VIEWLINK-V2`, `SRC-CODE-PROFILE-CLASS-AMOUNT-ASSOCIATION-V2`.

## Evidence boundary

These are this adapter's reviewed validation and preservation rules. They do not establish deployed framework binary equivalence, live import success, cleanup support or permission to submit a package. Missing schema or identity evidence remains blocking, and the normal target, dependency, preview, approval and reconciliation requirements still apply.

The developer evidence register retains source locations, classifications, captures and package provenance outside the customer package. This policy contains no source-code excerpts or environment-specific export details and does not grant publication clearance for the underlying evidence.
